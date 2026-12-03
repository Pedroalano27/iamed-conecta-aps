"""Verificações de estrutura estática e contratos reais da API, sem rede externa."""
import json
import unittest
from html.parser import HTMLParser
from pathlib import Path
from fastapi.testclient import TestClient
from servidor import main, events

ROOT = Path(__file__).resolve().parents[1]
client = TestClient(main.app)
_sessao = client.post("/api/login", json={"perfil": "medico", "pin": main.sessao._pin()}).json()
client.headers.update({"Authorization": f"Bearer {_sessao['token']}"})  # telas da equipe exigem sessão


class Markup(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.links, self.scripts, self.labels = [], [], [], []
        self.checkboxes = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.append(a["id"])
        if tag == "label" and "for" in a:
            self.labels.append(a["for"])
        if tag == "script":
            self.scripts.append(a.get("src"))
        if tag == "input" and a.get("type") == "checkbox":
            self.checkboxes.append(a)
        for attr in ("src", "href"):
            if a.get(attr, "").endswith((".js", ".css", ".html")):
                self.links.append(a[attr])


class Contratos(unittest.TestCase):
    def setUp(self):
        main.FILA.clear()
        main.RASC.db.clear()
        events.clear()

    def entrada(self, **extra):
        data = {"consentimento": True, "quem_preenche": "acs", "relato": "O remédio acabou faz 4 dias",
                "alarmes": {k: "nao" for k in main._regras_has()["alarmes"]}, **extra}
        r = client.post("/api/acolhe/entrada", json=data)
        self.assertEqual(r.status_code, 200)
        return r.json()

    def rascunho(self):
        case = self.entrada()
        demo = json.loads((ROOT / "demo_teleconsulta.json").read_text(encoding="utf-8"))
        r = client.post(f"/api/acolhe/{case['id']}/orientacoes", json={"participantes_concordam": True,
                        "segmentos": demo["segmentos"], "medico": "medico-teste"})
        self.assertEqual(r.status_code, 200)
        return r.json(), case, demo

    def test_html_estatico(self):
        for file in ROOT.glob("*.html"):
            parser = Markup()
            parser.feed(file.read_text(encoding="utf-8"))
            self.assertEqual(len(parser.ids), len(set(parser.ids)), file.name)
            for target in parser.labels:
                self.assertIn(target, parser.ids, file.name)
            for link in parser.links:
                self.assertFalse(link.startswith("http"), file.name)
                self.assertTrue((ROOT / link).exists(), link)
            for checkbox in parser.checkboxes:
                if checkbox.get("id") in ("consentimento", "concordancia", "declaracao"):
                    self.assertNotIn("checked", checkbox, file.name)
        patient = (ROOT / "paciente.html").read_text(encoding="utf-8")
        self.assertLess(patient.index('src="paciente.js"'), patient.index('src="app.js"'))
        tele = (ROOT / "teleconsulta.html").read_text(encoding="utf-8")
        self.assertIn('aria-modal="true"', tele)
        self.assertIn('aria-describedby="confirmacao-mensagem"', tele)

        self.assertIn('id="humano-modal"', patient)
        self.assertIn('id="consentimento-erro"', patient)
        self.assertIn('id="alarme-live" role="alert" aria-live="assertive"', patient)
        self.assertIn('aria-label="Ouvir a pergunta"', patient)
        self.assertIn('id="passo-texto" class="sr-only"', patient)
        self.assertIn('id="progresso" data-step="1" aria-hidden="true"', patient)
        self.assertIn('aria-controls="modos-persistentes"', patient)
        self.assertEqual(patient.count('data-resposta='), 3)
        self.assertIn('aria-describedby="orient-restricao orient-aprovar-mensagem"', tele)

    def test_fatos_e_autoria(self):
        for who in ("paciente", "acompanhante", "acs"):
            case = self.entrada()
            self.assertTrue(case["fatos_para_confirmar"])
            self.assertTrue(case["lacunas"])
            for action in ("confirmar", "corrigir", "nao_sei", "pendente"):
                r = client.post(f"/api/acolhe/{case['id']}/fatos", json={"campo": "sem_remedio", "acao": action,
                                "valor": "presente", "quem": who})
                self.assertEqual(r.status_code, 200)
                self.assertIn("não valida", r.json()["aviso"])
            item = client.get(f"/api/acolhe/{case['id']}").json()
            self.assertEqual(len(item["fatos"]), 4)
            self.assertTrue(all(f["rotulo"] and f["quando"] for f in item["fatos"]))
            self.assertTrue(all(l["pergunta_sugerida"] for l in item["decisao"]["lacunas"]))

    def test_alarme_e_humano(self):
        human = self.entrada(relato="", quem_preenche="familiar", alarmes={})
        self.assertEqual(human["fatos_para_confirmar"], [])
        self.assertIsNone(main.FILA[human["id"]]["extracao"])
        r = client.post(f"/api/acolhe/{human['id']}/fatos", json={"campo": "dor_peito", "acao": "corrigir", "valor": "sim"})
        self.assertTrue(r.json()["subiu_prioridade"])
        self.assertEqual(r.json()["prioridade"], "imediato")
        maria = self.entrada(relato="Aperto no peito desde cedo, suando frio, não tenho falta de ar", alarmes={"dor_peito": "sim"})
        self.assertTrue(maria["ligar_192"])

    def test_aprovacao_versao_idempotencia_e_descarte(self):
        draft, case, demo = self.rascunho()
        rid = draft["id"]
        self.assertEqual(draft["transcricao"], "descartada_apos_geracao")
        self.assertNotIn("segmentos", draft)
        self.assertEqual(client.get(f"/api/orientacoes/{rid}").json()["estado"], "em_revisao")
        send = {"chave_idempotencia": "chave-teste", "usuario": "medico-teste"}
        self.assertEqual(client.post(f"/api/orientacoes/{rid}/enviar", json=send).status_code, 409)
        body = {"texto": draft["texto_atual"], "medico": "medico-teste", "declaracao": False}
        self.assertEqual(client.post(f"/api/orientacoes/{rid}/aprovar", json=body).status_code, 400)
        body["declaracao"] = True
        r = client.post(f"/api/orientacoes/{rid}/aprovar", json=body)
        self.assertEqual(r.status_code, 409)
        self.assertTrue(r.json()["detail"]["requer_confirmacao_reforcada"])
        self.assertIn("Você está aprovando", r.json()["detail"]["mensagem"])
        body["confirmacao_reforcada"] = True
        self.assertEqual(client.post(f"/api/orientacoes/{rid}/aprovar", json=body).status_code, 200)
        self.assertEqual(client.post(f"/api/orientacoes/{rid}/enviar", json={**send, "simular_falha": True}).json()["estado"], "falha_envio")
        one = client.post(f"/api/orientacoes/{rid}/enviar", json=send).json()
        two = client.post(f"/api/orientacoes/{rid}/enviar", json=send).json()
        self.assertEqual(one, two)
        r = client.post(f"/api/orientacoes/{rid}/descartar-trechos").json()
        self.assertFalse(r["trechos_retidos"])
        self.assertTrue(r["aprovacao"])
        self.assertTrue(all(i["evidencia"] is None for i in r["itens"]))
        r = client.post(f"/api/orientacoes/{rid}/salvar", json={"texto": body["texto"] + "\nTexto manual de teste"}).json()
        self.assertIsNone(r["aprovacao"])
        self.assertEqual(r["versao"], 2)

    def test_recusa_e_ia_indisponivel(self):
        case = self.entrada()
        url = f"/api/acolhe/{case['id']}/orientacoes"
        self.assertEqual(client.post(url, json={"participantes_concordam": False, "segmentos": [{"id": "s1", "texto": "teste"}]}).status_code, 400)
        self.assertEqual(client.post(url, json={"participantes_concordam": False, "notas_medico": "FALHA_IA"}).status_code, 503)


if __name__ == "__main__":
    unittest.main(verbosity=2)
