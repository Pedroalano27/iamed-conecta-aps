"""Publica o AcolheAPS num Space Docker do Hugging Face, sem depender do PC.

Uso (na raiz "IA MED", depois de `ml/.venv/Scripts/hf auth login` com um token de ESCRITA):
  ml/.venv/Scripts/python.exe base/infra/hf_space/publicar_space.py preparar
      cria o repositório PRIVADO do modelo NER e envia o modelo; cria o Space PÚBLICO; define o PIN
      (aleatório, salvo em trabalho/entregas/online/ACESSO_SPACE.local.txt).
      Depois o Pedro cola nos Secrets do Space: HF_TOKEN (token de LEITURA) e, se quiser, MARITACA_API_KEY.
  ml/.venv/Scripts/python.exe base/infra/hf_space/publicar_space.py publicar [commit=HEAD]
      envia o código do commit (só o que o app precisa) e dispara o build.

Nenhuma chave é impressa nem gravada pelo script. O token fica no cache do `hf auth login`.
"""
from __future__ import annotations

import fnmatch
import io
import secrets
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

from huggingface_hub import HfApi

RAIZ = Path(__file__).resolve().parents[3]
DONO = "Pedalano27"
SPACE = f"{DONO}/acolheaps"
MODELO = f"{DONO}/acolheaps-ner-pii"
ACESSO = RAIZ / "trabalho/entregas/online/ACESSO_SPACE.local.txt"
URL = f"https://{DONO.lower()}-acolheaps.hf.space"
# Mesma lista branca do base/Dockerfile.dockerignore (nada de testes, dados ou .env).
INCLUIR = ["base/requirements.txt", "base/app/*.py", "base/configs/*.yaml", "base/web/acolhe/*.html",
           "base/web/acolhe/*.js", "base/web/acolhe/*.css", "base/web/acolhe/*.json",
           "base/web/acolhe/audio/*.mp3", "base/web/acolhe/audio/manifest.json",
           "base/web/acolhe/fonts/*.woff2", "base/web/acolhe/fonts/OFL.txt",
           "base/data/demo_cache/*.json", "ml/ner_pii/servico.py", "ml/asr/servico.py"]
RAIZ_SPACE = {"base/infra/hf_space/Dockerfile": "Dockerfile", "base/infra/hf_space/start.sh": "start.sh",
              "base/infra/hf_space/README.md": "README.md"}


def pin() -> str:
    if ACESSO.exists():
        for linha in ACESSO.read_text(encoding="utf-8").splitlines():
            if linha.startswith("PIN da equipe: "):
                return linha.split(": ", 1)[1].strip()
    return str(secrets.randbelow(900000) + 100000)


def preparar(api: HfApi) -> None:
    print("Conta:", api.whoami()["name"])
    api.create_repo(MODELO, repo_type="model", private=True, exist_ok=True)
    api.upload_folder(folder_path=str(RAIZ / "ml/runs/bertimbau/modelo"), repo_id=MODELO, repo_type="model",
                      ignore_patterns=["training_args.bin"], commit_message="Modelo NER de dados pessoais (BERTimbau)")
    print("Modelo NER enviado (privado):", MODELO)
    api.create_repo(SPACE, repo_type="space", space_sdk="docker", private=False, exist_ok=True)
    p = pin()
    api.add_space_secret(SPACE, "ACOLHE_DEMO_PIN", p)
    ACESSO.write_text(f"AcolheAPS no Hugging Face (independente do PC)\nEndereço: {URL}/static/acolhe/index.html\n"
                      f"Página do Space: https://huggingface.co/spaces/{SPACE}\nPIN da equipe: {p}\n", encoding="utf-8")
    print("Space criado (público):", f"https://huggingface.co/spaces/{SPACE}")
    print("PIN salvo em", ACESSO.relative_to(RAIZ))
    print("\nAgora, em https://huggingface.co/spaces/%s/settings → Variables and secrets → New secret:" % SPACE)
    print("  HF_TOKEN          = um token de LEITURA seu (para o build baixar o modelo privado)")
    print("  MARITACA_API_KEY  = a chave da Maritaca (opcional; sem ela o app fica em replay)")


def publicar(api: HfApi, commit: str) -> None:
    arquivos = subprocess.run(["git", "ls-files"], cwd=RAIZ, capture_output=True, text=True, check=True).stdout.split()
    escolhidos = [a for a in arquivos if any(fnmatch.fnmatch(a, p) for p in INCLUIR) or a in RAIZ_SPACE]
    tar = subprocess.run(["git", "archive", "--format=tar", commit, *escolhidos], cwd=RAIZ,
                         capture_output=True, check=True).stdout
    with tempfile.TemporaryDirectory() as tmp:
        with tarfile.open(fileobj=io.BytesIO(tar)) as t:
            for m in t.getmembers():
                if not m.isfile():
                    continue
                destino = Path(tmp) / RAIZ_SPACE.get(m.name, m.name)
                destino.parent.mkdir(parents=True, exist_ok=True)
                destino.write_bytes(t.extractfile(m).read())
        versao = subprocess.run(["git", "rev-parse", "--short", commit], cwd=RAIZ, capture_output=True,
                                text=True, check=True).stdout.strip()
        api.add_space_variable(SPACE, "ACOLHE_VERSAO", f"space-{versao}")
        api.upload_folder(folder_path=tmp, repo_id=SPACE, repo_type="space", delete_patterns=["base/**", "ml/**"],
                          commit_message=f"AcolheAPS {versao}")
    print(f"Código {versao} enviado ({len(escolhidos)} arquivos). O build leva de 10 a 20 min.")
    print("Acompanhe:", f"https://huggingface.co/spaces/{SPACE}?logs=build")
    print("Endereço:", f"{URL}/static/acolhe/index.html")


if __name__ == "__main__":
    api = HfApi()
    acao = sys.argv[1] if len(sys.argv) > 1 else ""
    if acao == "preparar":
        preparar(api)
    elif acao == "publicar":
        publicar(api, sys.argv[2] if len(sys.argv) > 2 else "HEAD")
    else:
        sys.exit(__doc__)
