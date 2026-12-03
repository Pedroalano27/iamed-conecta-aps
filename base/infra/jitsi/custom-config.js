// Configuracoes personalizadas do AcolheAPS para o container web do docker-jitsi-meet.
// Este arquivo e anexado ao final de /config/config.js na inicializacao do container web.
// Prototipo com dados sinteticos — sem servicos de terceiros.

config = config || {};

// Conexao XMPP pelo mesmo endereco em que a sala foi aberta. Assim a demo funciona em
// http://localhost:8001 (contexto seguro para camera/microfone, sem aceitar certificado)
// e em https://<IP>:8443 na rede local, sem depender do PUBLIC_URL fixo do template.
config.bosh = location.origin + '/http-bind';
config.websocket = (location.protocol === 'https:' ? 'wss://' : 'ws://') + location.host + '/xmpp-websocket';

// Idioma padrao em portugues do Brasil.
config.defaultLanguage = 'ptBR';

// Paciente entra direto pelo navegador do celular sem ser redirecionado para instalar aplicativo.
config.disableDeepLinking = true;

// Pre-entrada simplificada para acesso direto via link (preview de camera/microfone e botao de entrar,
// sem opcoes extras de ligacao telefonica ou entrada sem audio).
// No embutimento via iframe (jitsi.js), prejoinConfig.enabled e desligado por configOverwrite.
config.prejoinConfig = Object.assign({}, config.prejoinConfig, {
    enabled: true,
    hideDisplayName: false,
    hideExtraJoinButtons: ['no-audio', 'by-phone']
});
config.requireDisplayName = false;
config.enableWelcomePage = false;
config.enableClosePage = false;

// Botoes minimos para reduzir ruido visual na teleconsulta.
config.toolbarButtons = [
    'microphone',
    'camera',
    'hangup',
    'fullscreen'
];
config.hideConferenceSubject = true;
config.enableInsecureRoomNameWarning = false;

// Desliga gravacao (nuvem e local) e integracoes de armazenamento externo.
config.recordingService = {
    enabled: false,
    sharingEnabled: false,
    hideStorageWarning: true
};
config.localRecording = {
    disable: true,
    notifyAllParticipants: false
};
config.fileRecordingsEnabled = false;
config.dropbox = undefined;

// Desliga transmissao ao vivo (live streaming).
config.liveStreaming = {
    enabled: false
};
config.liveStreamingEnabled = false;

// Desliga convites, discagem telefonica e busca de contatos.
config.disableInviteFunctions = true;
config.dialInNumbersUrl = '';
config.dialInConfCodeUrl = '';
config.inviteServiceUrl = '';
config.inviteServiceCallFlowsUrl = '';
config.peopleSearchUrl = '';
config.hideAddRoomButton = true;

// Desliga integracoes e requisicoes a terceiros (Gravatar, analytics, calendario, Giphy, STUN publico).
config.disableThirdPartyRequests = true;
config.gravatar = {
    disabled: true
};
config.analytics = {
    disabled: true
};
config.enableCalendarIntegration = false;
config.googleApiApplicationClientID = undefined;
config.microsoftApiApplicationClientID = undefined;
config.giphy = {
    enabled: false
};
config.feedbackPercentage = 0;
config.disablePolls = true;
config.disableReactions = true;

// Mantem o trafego de midia passando pelo JVB local, evitando consultas a servidores STUN de terceiros.
config.p2p = Object.assign({}, config.p2p, {
    enabled: false,
    stunServers: []
});
