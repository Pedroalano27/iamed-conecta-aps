# Subir o AcolheAPS numa UBS em 10 minutos

Roteiro para ensaio local com dados sintéticos. Separe um computador com Docker Compose v2, contêineres Linux e o diretório do modelo BERTimbau do projeto com `config.json`, `model.safetensors` e o tokenizer. O primeiro build e o download opcional do modelo de voz dependem da rede e podem levar mais de 10 minutos. O modelo NER é fornecido como artefato à parte.

1. A partir de `base`, copie `infra/ubs/.env.example` para `infra/ubs/.env` e preencha `ACOLHE_DEMO_PIN`. Se necessário, aponte `NER_MODELO_DIR` para o modelo. Caminhos relativos partem de `base`.
2. Valide a configuração e suba a API e o NER.

   ```sh
   docker compose --env-file infra/ubs/.env config --quiet
   docker compose --env-file infra/ubs/.env up -d --build --wait
   ```

3. Abra `http://localhost:8080/`, selecione **Carregar demo** e entre com o PIN de ensaio. `GET /api/saude` devolve `{"ok":true}` quando a API está pronta para responder. A resposta cobre a API. Confira o NER e o ASR separadamente.
4. Para habilitar a transcrição local por CPU, acrescente o perfil `asr`. O padrão é Whisper `small` e o Compose mantém o modelo em volume próprio após o download inicial. O tempo de transcrição por CPU precisa ser medido no equipamento da UBS.

   ```sh
   docker compose --env-file infra/ubs/.env --profile asr up -d --build --wait
   docker compose --env-file infra/ubs/.env exec app python -c "from urllib.request import urlopen; print(urlopen('http://127.0.0.1:8767/saude').read().decode())"
   ```

O padrão `replay` usa respostas gravadas de casos sintéticos. NER e ASR escutam apenas no loopback do app dentro do conjunto de contêineres. O mascaramento continua obrigatório antes de qualquer chamada a um provedor externo. SQLite e auditoria ficam no volume `estado`. Mantenha uma instância do app enquanto a sinalização e o áudio temporário estiverem em memória.

O Compose publica o app apenas em `127.0.0.1`. Para uso em outros aparelhos, configure HTTPS no acesso institucional e verifique o vídeo e a captação do microfone na rede da UBS. O vídeo WebRTC usa a configuração ICE do app. A instalação separada de Jitsi está descrita no seu [guia](../jitsi/README.md). O acesso a dados reais depende da integração de identidade e da aprovação do piloto pela UBS.

Para parar os serviços deste ensaio e preservar os dados, use `docker compose --env-file infra/ubs/.env --profile asr stop`.
