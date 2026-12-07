"""Monta as cenas C01-C03 e C05-C09 (a C04 tem script próprio) a partir dos takes brutos.

Layout comum (1920x1080):
  - moldura: número/título da cena, logo, aviso "protótipo não validado clinicamente · dados sintéticos" e selo de origem;
  - área de tela: celular 388x830 em (502,132) ou computador 1280x720 em (56,150);
  - painel à direita (x 1380-1864): o que a pessoa faz, o que o sistema faz e o benefício, com as três linguagens visuais
    (IA = verde, regras = âmbar, supervisão humana = branco) e o selo de simulação quando houver;
  - legendas ficam abaixo de y=962 (não cobrem botões nem informação clínica).
Os takes só são recortados e escalados de forma uniforme; trechos são cortes diretos, sem acelerar.
Uso: python cenas.py [C01 C02 ...]
"""
import sys
from compor import compor
from lib_video import *

RAW = PROD / "takes/brutos"
CEL = dict(tam=(824, 1760), larg=388, pos=(502, 132))
CEL_DIR = dict(tam=(824, 1760), larg=388, pos=(502, 132))
PC_PAG = (192, 0, 2496, 1404)     # páginas com contêiner central (fila, caso, acompanhamento, painel)
PC_TELE = (128, 0, 2624, 1476)    # teleconsulta (layout mais largo)


def pc(crop=PC_PAG):
    return dict(crop=crop, larg=1280, pos=(56, 150))


def tag(cls, txt):
    return f'<span class="tag {cls}">{txt}</span>'


def painel(linhas, y0=150, extra=""):
    """linhas: [(rótulo, texto, [tags])]"""
    h = []
    for rot, txt, tags in linhas:
        tg = "".join(tag(c, t) for c, t in tags)
        h.append(f'<div class="card" style="margin-bottom:18px;padding:18px 22px">'
                 f'<div style="font-size:18px;font-weight:700;letter-spacing:.05em;text-transform:uppercase;color:#4d6170;margin-bottom:6px">{rot}</div>'
                 f'<p style="font-size:23px;line-height:1.3;margin:0 0 {10 if tg else 0}px">{txt}</p>'
                 f'<div style="display:flex;flex-wrap:wrap;gap:8px">{tg}</div></div>')
    return f'<div class="abs" style="left:1380px;top:{y0}px;width:484px">{"".join(h)}{extra}</div>'


def selo(txt, cls="sim", x=56, y=96):
    return f'<div class="abs" style="left:{x}px;top:{y}px">{tag(cls, txt)}</div>'


def rotulo(txt, x, y):
    return f'<div class="abs lbl" style="left:{x}px;top:{y}px">{txt}</div>'


def caixa(x, y, w, h, cor="#6fe0c3"):
    return f'<div class="abs" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;border:5px solid {cor};border-radius:12px"></div>'


def cartao(x, y, w, titulo, corpo, tags=(), fonte=22):
    tg = "".join(tag(c, t) for c, t in tags)
    return (f'<div class="abs card" style="left:{x}px;top:{y}px;width:{w}px">'
            f'<div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:10px">{tg}</div>'
            f'<h3>{titulo}</h3><p style="font-size:{fonte}px">{corpo}</p></div>')


def pngs(nome, itens):
    """itens: [(html, t0, t1)] -> lista de PNGs temporizados."""
    spec, out = [], []
    for i, (html, t0, t1) in enumerate(itens):
        p = TMP / f"{nome}_{i}.png"
        spec.append({"arquivo": str(p), "html": html})
        out.append({"src": p, "t0": t0, "t1": t1, "fade": 0.25})
    overlays(spec, nome)
    return out


def base(nome, html):
    p = TMP / f"{nome}_base.png"
    overlays([{"arquivo": str(p), "html": html}], nome + "_base")
    return [p]


def segs(src, partes, lay):
    """partes: [(ss, dur)] em sequência a partir de t=0; lay: dict de layout (ou lista, um por parte)."""
    out, t = [], 0.0
    for i, (ss, d) in enumerate(partes):
        L = lay[i] if isinstance(lay, list) else lay
        out.append({"src": src, "ss": ss, "t0": round(t, 3), "t1": round(t + d, 3), **L})
        t += d
    return out, round(t, 3)


# ---------------------------------------------------------------- cenas
def c01():
    src = RAW / "C01_paciente.mp4"
    cam, dur = segs(src, [(0.2, 3.6), (7.6, 10.4)], CEL)
    html = moldura("01", "Acolhimento e conversa guiada", "IA real ao vivo (Maritaca) · cópia isolada · falas do caso real") + painel([
        ("O Otávio faz", "Escolhe falar, digitar ou pedir ajuda e conta o motivo do contato.", [("humano", "Paciente")]),
        ("O sistema faz", "A IA conduz a conversa e pergunta o que falta, como sintomas de alarme.", [("ia", "IA · conversa guiada")]),
        ("Benefício", "Acolhimento a qualquer hora, sem fila na porta da UBS.", []),
    ])
    extra = pngs("c01", [(caixa(497, 362, 398, 112), 0.4, 3.6)])
    return dict(id="C01", dur=dur, pngs_base=base("c01", html), camadas=cam, pngs=extra)


def c02():
    src = RAW / "C01_paciente.mp4"
    cam, dur = segs(src, [(74.6, 11.0)], CEL)
    html = moldura("02", "Privacidade e extração estruturada", "Extração: IA real ao vivo · filtro de privacidade: registro do caso real") + painel([
        ("Antes da IA", "Filtro de dados pessoais. No registro real do Otávio: modelo de privacidade ativo, 0 dados pessoais no relato.", [("regra", "Filtro de privacidade")]),
        ("O sistema faz", "A IA transforma a conversa em fatos clínicos, cada um com a frase de origem.", [("ia", "IA · extração")]),
        ("O Otávio faz", "Confirma, corrige ou deixa pendente cada fato.", [("humano", "Paciente confere")]),
        ("Benefício", "A equipe recebe a informação organizada e confirmada.", []),
    ])
    return dict(id="C02", dur=dur, pngs_base=base("c02", html), camadas=cam,
                pngs=pngs("c02", [(caixa(497, 398, 398, 145), 0.3, 3.0)]))


def c03():
    a = RAW / "C03a_emergencia.mp4"
    b = RAW / "C03b_triagem.mp4"
    cam = [{"src": a, "ss": 0.0, "t0": 0.0, "t1": 4.4, **CEL}]
    cb, _ = segs(b, [(4.6, 4.2), (12.4, 2.4)], pc())
    for c in cb:
        c["t0"] += 4.4; c["t1"] += 4.4
    cam += cb
    html = moldura("03", "Emergência, prioridade e revisão", "Regras clínicas determinísticas · decisão da equipe")
    linhas_a = painel([
        ("Outro caso (fictício)", "Dor no peito agora: a resposta não espera a IA nem a equipe.", [("regra", "Regra fixa · ligue 192")]),
        ("O sistema faz", "Orienta ligar 192 na hora. O app não liga para o SAMU.", []),
        ("Benefício", "Sinal de alarme nunca fica parado na fila.", []),
    ])
    linhas_b = painel([
        ("Caso do Otávio", "Regras sugerem a prioridade e mostram a evidência e o que falta saber.", [("regra", "Regras · prioridade")]),
        ("A equipe faz", "Revisa o caso e decide o encaminhamento: teleconsulta.", [("humano", "Equipe decide")]),
        ("Benefício", "Prioridade transparente, com o motivo à vista.", []),
    ])
    extra = pngs("c03", [
        (linhas_a + selo("Outro paciente · caso fictício", "sim"), 0.0, 4.4),
        (linhas_b + selo("Caso do Otávio", "real"), 4.4, 11.0),
    ])
    return dict(id="C03", dur=11.0, pngs_base=base("c03", html), camadas=cam, pngs=extra)


def c05():
    src = RAW / "C05_documentacao.mp4"
    m = marcas("C05_documentacao")
    partes = [(m["transcricao"] - 0.3, 3.6), (m["evidencia"] - 0.3, 3.6), (m["edicao"] + 0.5, 3.4),
              (m["declaracao"] - 0.2, 5.6), (m["pec"] - 0.2, 3.8)]
    cam, dur = segs(src, partes, pc(PC_TELE))
    # último trecho: exportação SOAP na página do caso (take C05s, logo após a aprovação)
    cam[-1].update(src=RAW / "C05s_soap.mp4", ss=1.2, crop=(1500, 100, 1440, 810))
    html = moldura("05", "Transcrição, documentação e aprovação",
                   "Transcrição, resumo e orientações gerados na consulta real · revisão reproduzida na cópia isolada")
    t = [0]
    for _, d in partes:
        t.append(round(t[-1] + d, 3))
    extra = pngs("c05", [
        (painel([("O sistema faz", "Transcreve a consulta e a IA gera resumo e orientações.", [("ia", "IA · resumo e orientações")]),
                 ("Atenção", "Item com dúvida fica bloqueado até o médico conferir.", [("regra", "Bloqueio por regra")])]), t[0], t[2]),
        (painel([("O médico faz", "Confere a evidência na fala original, resolve a pendência e aprova.", [("humano", "Médico aprova")]),
                 ("Benefício", "Documentação pronta para revisar, sem começar do zero.", [])]), t[2], t[4]),
        (painel([("Saída", "Resumo em SOAP para colar no prontuário (cópia manual, sem integração automática).", [("humano", "Apoio ao registro")])]), t[4], t[5]),
    ])
    return dict(id="C05", dur=dur, pngs_base=base("c05", html), camadas=cam, pngs=extra)


def c06():
    src = RAW / "C06_plano.mp4"
    m = marcas("C06_plano")
    partes = [(m["orientacoes"], 2.3), (m["plano"] + 0.7, 6.0), (m["pergunta"] - 0.6, 6.7)]
    cam, dur = segs(src, partes, CEL)
    html = moldura("06", "Plano de cuidado e assistente", "Orientações aprovadas pelo médico · assistente: IA real ao vivo")
    extra = pngs("c06", [
        (painel([("O Otávio faz", "Abre as orientações aprovadas e marca as tarefas feitas.", [("humano", "Paciente")]),
                 ("O sistema faz", "Transforma as orientações aprovadas em plano com tarefas e lembrete do retorno.", [("regra", "Plano por regras")]),
                 ("Benefício", "O combinado na consulta vira rotina no celular.", [])]), 0, 8.3),
        (painel([("O Otávio pergunta", "“Quando eu tenho que voltar na UBS?”", [("humano", "Paciente")]),
                 ("O sistema faz", "A IA responde só com o texto aprovado e mostra o trecho de onde tirou.", [("ia", "IA · assistente")]),
                 ("Limite", "Não muda remédio nem conduta; emergência: ligue 192.", [("regra", "Filtro de segurança")])]), 8.3, dur),
    ])
    return dict(id="C06", dur=dur, pngs_base=base("c06", html), camadas=cam, pngs=extra)


def c07():
    cel = RAW / "C07_monitoramento.mp4"
    eq = RAW / "C07e_equipe.mp4"
    m = marcas("C07_monitoramento")
    me = marcas("C07e_equipe")
    cam, t = segs(cel, [(m["pa_registradas"] - 0.2, 2.6), (m["dificuldade"] - 0.5, 1.8), (m["piorei"] - 0.5, 3.2)], CEL)
    ce, t2 = segs(eq, [(me["fila"], 2.4), (me["longitudinal"] - 0.1, 4.0)], pc())
    for c in ce:
        c["t0"] += t; c["t1"] += t
    cam += ce
    dur = round(t + t2, 3)
    html = moldura("07", "Monitoramento, reavaliação e síntese longitudinal",
                   "Aferições e piora: simulação na cópia isolada · síntese: IA real ao vivo")
    sint = ("Paciente com 3 aferições de pressão arterial registradas no período, com média de 150,7/95,3 mmHg "
            "(mínima 138/88, máxima 168/104), tendência de elevação e 1 aferição acima da meta. Houve 1 check-in "
            "registrado, com relato de piora. [...] 2 de 9 tarefas foram realizadas [...]; a dificuldade relatada "
            "[...] refere-se a evitar frituras e alimentos ultraprocessados.")
    extra = pngs("c07", [
        (painel([("O Otávio faz", "Registra a pressão, avisa uma dificuldade e responde que piorou.", [("humano", "Paciente")]),
                 ("O sistema faz", "Regras marcam a pressão acima da meta e devolvem o caso à fila como prioritário.", [("regra", "Regras · exceção")]),
                 ("Benefício", "A piora chega à equipe sem esperar o retorno marcado.", [])])
         + selo("Simulação · dias seguintes", "sim"), 0, t),
        (selo("Equipe da UBS", "real"), t, dur),
        (cartao(1380, 150, 484, "Síntese para a reavaliação", sint,
                [("ia", "IA · síntese longitudinal"), ("real", "Resposta da API · sem tela no protótipo")], fonte=19), t + 2.4, dur),
        (cartao(1380, 150, 484, "Fila de acolhimento", "O caso voltou como <b>prioritário</b>, com a etiqueta <b>Check-in: piorou</b>.",
                [("regra", "Regras · exceção")]), t, t + 2.4),
    ])
    return dict(id="C07", dur=dur, pngs_base=base("c07", html), camadas=cam, pngs=extra)


def c08():
    a = RAW / "C08a_acompanhamento.mp4"
    g = RAW / "C08_gestao.mp4"
    mg = marcas("C08_gestao")
    cam, t = segs(a, [(0.2, 5.0)], pc())
    cg, t2 = segs(g, [(mg["indicadores"] + 0.1, 3.0), (mg["territorio"] - 0.1, 2.0), (mg["gerado"] - 0.2, 4.0),
                      (mg["declaracao"] - 0.3, 3.0)], pc())
    for c in cg:
        c["t0"] += t; c["t1"] += t
    cam += cg
    dur = round(t + t2, 3)
    html = moldura("08", "Acompanhamento por exceção e gestão territorial",
                   "Diagnóstico: IA real ao vivo · território sintético + dados públicos (Vigitel, SIH/SUS)")
    extra = pngs("c08", [
        (painel([("A equipe faz", "Filtra quem precisa de atenção: 1 de 13 casos.", [("humano", "Equipe")]),
                 ("O sistema faz", "Regras separam piora, atraso e silêncio.", [("regra", "Regras · exceção")]),
                 ("Benefício", "Tempo da equipe vai para quem precisa.", [])]), 0, t + 5.0),
        (painel([("O sistema faz", "A IA analisa só dados agregados, sem dado pessoal, e propõe ações com indicador de origem.", [("ia", "IA · diagnóstico do território")]),
                 ("Verificação", "Números conferidos automaticamente contra a entrada.", [("regra", "Verificador")]),
                 ("O gestor faz", "Revisa, declara e aprova antes de adotar.", [("humano", "Gestor aprova")])]), t + 5.0, dur),
    ])
    return dict(id="C08", dur=dur, pngs_base=base("c08", html), camadas=cam, pngs=extra)


def c09():
    html = (f'<img class="abs" src="{logo_url()}" style="left:50%;top:330px;transform:translateX(-50%);height:120px">'
            '<div class="abs" style="left:0;right:0;top:520px;text-align:center;color:#fff;font-size:54px;font-weight:700;line-height:1.35">'
            'A IA organiza. O profissional decide.<br>O cuidado continua.</div>'
            f'<div class="abs foot" style="left:0;right:0;text-align:center">{AVISO}</div>')
    return dict(id="C09", dur=3.0, pngs_base=base("c09", html), camadas=[])


def marcas(nome):
    meta = json.loads((RAW / f"{nome}.json").read_text(encoding="utf-8"))
    return {m["rotulo"]: m["t"] for m in meta["marcas"]}


CENAS = dict(C01=c01, C02=c02, C03=c03, C05=c05, C06=c06, C07=c07, C08=c08, C09=c09)

if __name__ == "__main__":
    for cid in (sys.argv[1:] or list(CENAS)):
        c = CENAS[cid]()
        out = compor(c)
        print(cid, round(duracao(out), 2), "esperado", c["dur"])
