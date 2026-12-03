"""Fine-tune de NER de dados pessoais (PII) em português clínico, usando AnonyMED-BR (parte sintética e pública).

Uso:
  ml/.venv/Scripts/python.exe ml/ner_pii/train_ner.py --modelo neuralmind/bert-base-portuguese-cased --saida ml/runs/bertimbau
Saídas: métricas no conjunto de teste (seqeval, por entidade) em <saida>/metricas.json, além do modelo.
Também mede o baseline por regex (base/app/pii.py) no mesmo teste, para comparação justa.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parents[2]
DADOS = RAIZ / "dados/data/huggingface/Venturus/AnonyMED-BR"

# Agrupa as 19 subcategorias nas classes que importam para o produto (LGPD: o que identifica a pessoa).
GRUPO = {
    "PATIENT": "NOME", "DOCTOR": "NOME",
    "PHONE": "CONTATO", "EMAIL": "CONTATO",
    "IDNUM": "ID", "MEDICAL_RECORD": "ID", "HEALTH_PLAN": "ID",
    "STREET": "ENDERECO", "ZIP": "ENDERECO", "LOCATION_OTHER": "ENDERECO",
    "CITY": "LOCAL", "STATE": "LOCAL", "COUNTRY": "LOCAL",
    "HOSPITAL": "INSTITUICAO", "ORGANIZATION": "INSTITUICAO",
    "DATE": "DATA", "AGE": "IDADE", "PROFESSION": "PROFISSAO", "OTHER": "OUTRO",
}
CLASSES = sorted(set(GRUPO.values()))
LABELS = ["O"] + [f"{p}-{c}" for c in CLASSES for p in ("B", "I")]
L2I = {l: i for i, l in enumerate(LABELS)}
TAG = re.compile(r"<(/?)([A-Z_]+)(/?)>")


def destagar(marcado: str) -> tuple[str, list[tuple[int, int, str]]]:
    """Remove as tags <X>...</X/> e devolve texto limpo + spans (ini, fim, classe). Junta tags vizinhas iguais."""
    out, spans, pilha, pos = [], [], [], 0
    for m in TAG.finditer(marcado):
        out.append(marcado[pos:m.start()]); pos = m.end()
        n = sum(len(x) for x in out)
        fecha, nome = m.group(1) == "/", m.group(2)
        if not fecha:
            pilha.append((nome, n))
        elif pilha:
            nome0, ini = pilha.pop()
            if not pilha and nome0 in GRUPO:  # só o nível externo (dados têm <PHONE><PHONE>..)
                spans.append([ini, n, GRUPO[nome0]])
    out.append(marcado[pos:])
    texto = "".join(out)
    spans.sort()
    juntos = []
    for s in spans:  # "São" "Paulo" -> "São Paulo" quando só há espaço/hífen entre eles
        if juntos and juntos[-1][2] == s[2] and re.fullmatch(r"[\s\-]{0,2}", texto[juntos[-1][1]:s[0]]):
            juntos[-1][1] = s[1]
        else:
            juntos.append(s)
    return texto, [tuple(s) for s in juntos]


def carregar(nome: str) -> list[dict]:
    dados = json.loads((DADOS / nome).read_text(encoding="utf-8"))
    res = []
    for d in dados:
        t, sp = destagar(d["text"])
        res.append({"id": d["id"], "texto": t, "spans": sp})
    return res


def rotular_tokens(enc, spans, i_seq):
    labels = []
    offs = enc["offset_mapping"][i_seq]
    seq_ids = enc.sequence_ids(i_seq)
    for (a, b), sid in zip(offs, seq_ids):
        if sid is None or a == b:
            labels.append(-100); continue
        lab = "O"
        for (s, e, c) in spans:
            if a >= s and b <= e:
                lab = ("B-" if a == s else "I-") + c; break
            if a < e and b > s:  # sobreposição parcial
                lab = ("B-" if a <= s else "I-") + c; break
        labels.append(L2I[lab])
    return labels


def baseline_regex(teste):
    sys.path.insert(0, str(RAIZ / "base"))
    from app.pii import PADROES
    tp = fp = fn = 0
    alvo = {"CONTATO", "ID"}  # regex só cobre esses tipos; nome e endereço passam direto
    rec_nome = 0
    n_nome = 0
    for d in teste:
        gold = [(s, e) for s, e, c in d["spans"] if c in alvo]
        pred = [(m.start(), m.end()) for _, rx in PADROES for m in rx.finditer(d["texto"])]
        for g in gold:
            if any(p[0] < g[1] and p[1] > g[0] for p in pred): tp += 1
            else: fn += 1
        fp += sum(1 for p in pred if not any(p[0] < g[1] and p[1] > g[0] for g in gold))
        n_nome += sum(1 for _, _, c in d["spans"] if c == "NOME")
    prec = tp / (tp + fp) if tp + fp else 0
    rec = tp / (tp + fn) if tp + fn else 0
    return {"escopo": "CONTATO+ID (sobreposição)", "precisao": round(prec, 3), "recall": round(rec, 3),
            "recall_NOME": 0.0, "n_nomes_no_teste": n_nome,
            "obs": "regex não detecta nomes nem endereços"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--modelo", required=True)
    ap.add_argument("--saida", required=True)
    ap.add_argument("--epocas", type=float, default=6)
    ap.add_argument("--lr", type=float, default=5e-5)
    ap.add_argument("--bs", type=int, default=8)
    ap.add_argument("--maxlen", type=int, default=512)
    args = ap.parse_args()

    import torch
    from datasets import Dataset
    from seqeval.metrics import classification_report, f1_score, precision_score, recall_score
    from transformers import (AutoModelForTokenClassification, AutoTokenizer, DataCollatorForTokenClassification,
                              Trainer, TrainingArguments)

    saida = Path(args.saida); saida.mkdir(parents=True, exist_ok=True)
    tr, va, te = (carregar(f"clinical_deid_{n}_set.json") for n in ("training", "validation", "test"))
    print(f"docs treino={len(tr)} val={len(va)} teste={len(te)}", flush=True)

    tok = AutoTokenizer.from_pretrained(args.modelo)

    def janelas(docs):
        enc = tok([d["texto"] for d in docs], truncation=True, max_length=args.maxlen, stride=128,
                  return_overflowing_tokens=True, return_offsets_mapping=True)
        rows = {"input_ids": [], "attention_mask": [], "labels": [], "doc": []}
        for i in range(len(enc["input_ids"])):
            di = enc["overflow_to_sample_mapping"][i]
            rows["input_ids"].append(enc["input_ids"][i]); rows["attention_mask"].append(enc["attention_mask"][i])
            rows["labels"].append(rotular_tokens(enc, docs[di]["spans"], i)); rows["doc"].append(di)
        return Dataset.from_dict(rows)

    dtr, dva, dte = janelas(tr), janelas(va), janelas(te)
    model = AutoModelForTokenClassification.from_pretrained(
        args.modelo, num_labels=len(LABELS), id2label=dict(enumerate(LABELS)), label2id=L2I)

    def para_tags(pred, lab):
        P, G = [], []
        for p, l in zip(pred, lab):
            P.append([LABELS[a] for a, b in zip(p, l) if b != -100]); G.append([LABELS[b] for b in l if b != -100])
        return P, G

    def metricas(ev):
        P, G = para_tags(np.argmax(ev.predictions, -1), ev.label_ids)
        return {"f1": f1_score(G, P), "precisao": precision_score(G, P), "recall": recall_score(G, P)}

    targs = TrainingArguments(
        output_dir=str(saida / "ckpt"), num_train_epochs=args.epocas, learning_rate=args.lr,
        per_device_train_batch_size=args.bs, per_device_eval_batch_size=args.bs, gradient_accumulation_steps=2,
        warmup_steps=0.1, weight_decay=0.01, eval_strategy="epoch", save_strategy="epoch", save_total_limit=1,
        load_best_model_at_end=True, metric_for_best_model="f1", fp16=torch.cuda.is_available(),
        logging_steps=50, report_to=[], seed=42)
    trainer = Trainer(model=model, args=targs, train_dataset=dtr.remove_columns("doc"),
                      eval_dataset=dva.remove_columns("doc"), data_collator=DataCollatorForTokenClassification(tok),
                      compute_metrics=metricas)
    t0 = time.time(); trainer.train(); dur = time.time() - t0

    pr = trainer.predict(dte.remove_columns("doc"))
    P, G = para_tags(np.argmax(pr.predictions, -1), pr.label_ids)
    rep = classification_report(G, P, output_dict=True, zero_division=0)
    res = {
        "modelo": args.modelo, "minutos_treino": round(dur / 60, 1), "gpu": torch.cuda.get_device_name(0) if torch.cuda.is_available() else "cpu",
        "teste_sintetico": {"f1": round(f1_score(G, P), 4), "precisao": round(precision_score(G, P), 4), "recall": round(recall_score(G, P), 4)},
        "por_classe": {k: {m: round(float(v[m]), 4) for m in ("precision", "recall", "f1-score", "support")} for k, v in rep.items()},
        "baseline_regex": baseline_regex(te),
        "hiper": vars(args),
        "obs": "Teste = parte sintética pública do AnonyMED-BR (parte real não é pública). Métrica entity-level (seqeval).",
    }
    (saida / "metricas.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    trainer.save_model(str(saida / "modelo")); tok.save_pretrained(str(saida / "modelo"))
    import shutil; shutil.rmtree(saida / "ckpt", ignore_errors=True)
    print(json.dumps(res["teste_sintetico"]), res["por_classe"].get("NOME"), flush=True)


if __name__ == "__main__":
    main()
