"""Mede tokens e custo REAIS da IA por acolhimento e por teleconsulta (Maritaca, dados sintéticos).

- Acolhimento: as 8 personas de desenvolvimento passam pela conversa guiada REAL (conversa.turno_acolhimento)
  e pela extração REAL (extract.extrair). As falas do "paciente" vêm de um simulador (LLM); as chamadas do
  simulador são medidas à parte e NÃO entram no custo do acolhimento.
- Teleconsulta: uma transcrição sintética inédita (médico + paciente) passa pelos dois rascunhos REAIS
  (resumo_consulta.gerar e orientacoes.gerar). A transcrição de áudio é local (faster-whisper): custo de IA externa zero.

Uso, em base/ (a chave fica no base/.env e nunca é impressa):
  python -m tools.medir_custo --saida ../trabalho/entregas/medicoes/custo_AAAA-MM-DD.json
"""
from __future__ import annotations

import argparse
import json
import os
import platform
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from statistics import median
from time import monotonic
from unittest.mock import patch

import httpx

from app import conversa
from app.config import ROOT, load_task
from app.llm import MARITACA_MODELO_PADRAO
from app.triagem import carregar_regras

# Tarifa padrão S5-br-sp (docs.maritaca.ai/en/precos, conferida pelo Codex em 04/12), sem descontos.
PRECO_ENTRADA = Decimal("0.65") / 1_000_000
PRECO_SAIDA = Decimal("3.25") / 1_000_000

TRANSCRICAO = [  # consulta fictícia inédita, escrita para esta medição
    ("medico", "Bom dia, aqui é a doutora. A senhora preencheu o acolhimento ontem dizendo que a pressão estava alta. Como está hoje?"),
    ("paciente", "Bom dia doutora. Ontem medi na farmácia e deu dezesseis por dez. Hoje de manhã medi em casa e deu quinze por nove."),
    ("medico", "A senhora está tomando a losartana certinho? Duas vezes por dia?"),
    ("paciente", "Então, faz uma semana que acabou o remédio e eu não fui buscar porque estava cuidando do meu neto."),
    ("medico", "Entendi. Está sentindo dor no peito, falta de ar, dor de cabeça muito forte ou alguma mudança na visão?"),
    ("paciente", "Não, nada disso. Só um pouco de cansaço no fim do dia."),
    ("medico", "Certo. Vou deixar a receita da losartana cinquenta miligramas, um comprimido de manhã e um à noite. A senhora pode retirar hoje na farmácia da UBS."),
    ("paciente", "Pode deixar, minha filha passa lá hoje à tarde."),
    ("medico", "Quero que a senhora meça a pressão em casa por sete dias, sempre sentada, depois de cinco minutos de descanso, e anote os valores."),
    ("paciente", "Anoto num caderninho, tudo bem."),
    ("medico", "E vamos diminuir o sal na comida, nada de tempero pronto. Se tiver dor no peito, falta de ar ou a boca entortar, ligue 192 na hora."),
    ("paciente", "Entendi, doutora."),
    ("medico", "Vamos marcar o retorno com a enfermeira daqui a quinze dias para ver as medidas. Também vou pedir exame de creatinina e potássio."),
    ("paciente", "Tá bom. Obrigada, doutora."),
]


class Medidor:
    def __init__(self, post):
        self._post = post
        self.etapa = "app"
        self.chamadas: list[dict] = []

    def post(self, url, **kw):
        sistema = ""
        try:
            sistema = kw.get("json", {}).get("messages", [{}])[0].get("content", "")
        except (AttributeError, IndexError):
            pass
        quem = "simulador" if "PACIENTE SIMULADO" in sistema else self.etapa
        ini = monotonic()
        r = self._post(url, **kw)
        uso = {}
        try:
            uso = r.json().get("usage") or {}
        except ValueError:
            pass
        self.chamadas.append({"quem": quem, "status": r.status_code, "s": round(monotonic() - ini, 2),
                              "entrada": int(uso.get("prompt_tokens") or 0), "saida": int(uso.get("completion_tokens") or 0)})
        return r


def custo(ch: list[dict]) -> Decimal:
    return sum((PRECO_ENTRADA * c["entrada"] + PRECO_SAIDA * c["saida"] for c in ch), Decimal(0))


def resumo(ch: list[dict], n: int) -> dict:
    tot = custo(ch)
    return {"chamadas": len(ch), "chamadas_por_unidade": round(len(ch) / max(n, 1), 1),
            "tokens_entrada": sum(c["entrada"] for c in ch), "tokens_saida": sum(c["saida"] for c in ch),
            "custo_total_reais": str(round(tot, 4)), "custo_por_unidade_reais": str(round(tot / max(n, 1), 4)),
            "latencia_mediana_s": median([c["s"] for c in ch]) if ch else None,
            "erros_http": sum(c["status"] >= 400 for c in ch)}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--saida", type=Path, required=True)
    ap.add_argument("--personas", type=int, default=8)
    a = ap.parse_args()
    os.environ.update(LLM_PROVIDER="maritaca", LLM_RECORD="0")
    if not os.getenv("MARITACA_API_KEY", "").strip():
        from dotenv import load_dotenv
        load_dotenv(ROOT / ".env")
    if not os.getenv("MARITACA_API_KEY", "").strip():
        ap.error("MARITACA_API_KEY ausente (base/.env).")

    from eval import run_conversa
    from app import orientacoes, resumo_consulta

    regras = carregar_regras(ROOT / "configs/triagem_has.yaml")
    task = load_task("configs/acolhe_has.yaml")
    personas = json.loads((ROOT / "eval/conversa_personas_dev.json").read_text(encoding="utf-8"))[: a.personas]
    m = Medidor(httpx.post)
    feitos, falhas = 0, []
    with patch.object(httpx, "post", m.post):
        m.etapa = "acolhimento"
        for p in personas:
            try:
                run_conversa.simular(regras, task, p)
                feitos += 1
            except Exception as e:  # registra e segue: medição, não teste
                falhas.append({"id": p["id"], "erro": type(e).__name__})
        segs = [{"id": f"s{i}", "falante": f, "inicio": i * 8.0, "fim": i * 8.0 + 7, "texto": t}
                for i, (f, t) in enumerate(TRANSCRICAO, 1)]
        m.etapa = "teleconsulta_resumo"
        resumo_consulta.gerar(segs)
        m.etapa = "teleconsulta_orientacoes"
        orientacoes.gerar(segs)

    acolh = [c for c in m.chamadas if c["quem"] == "acolhimento"]
    tele = [c for c in m.chamadas if c["quem"].startswith("teleconsulta")]
    out = {
        "data": datetime.now().isoformat(timespec="minutes"), "maquina": f"{platform.system()} {platform.release()}",
        "modelo": os.getenv("MARITACA_MODEL") or MARITACA_MODELO_PADRAO,
        "tarifa_reais_por_milhao": {"entrada": "0.65", "saida": "3.25"},
        "ressalva": "Dados sintéticos; conversa de paciente simulado por LLM; tarifa padrão sem descontos.",
        "acolhimento": {"personas": feitos, "falhas": falhas, **resumo(acolh, feitos)},
        "teleconsulta": {"falas_transcricao": len(TRANSCRICAO), **resumo(tele, 1)},
        "simulador_excluido": resumo([c for c in m.chamadas if c["quem"] == "simulador"], 1),
    }
    a.saida.parent.mkdir(parents=True, exist_ok=True)
    a.saida.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
