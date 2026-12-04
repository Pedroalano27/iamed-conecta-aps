// Painel da UBS: lê /api/painel (só contagens) e mostra em blocos de números com explicação curta.
window.AcolhePainel = async function ({ $, api, esc, feedback, priorityName, badge }) {
  const num = (v) => (v === null || v === undefined ? "—" : String(v).replace(".", ","));
  const tempo = (min) => {
    if (min === null || min === undefined) return "—";
    if (min < 60) return `${num(Math.round(min))} min`;
    const h = Math.floor(min / 60), m = Math.round(min % 60);
    return h < 48 ? `${h} h${m ? ` ${m} min` : ""}` : `${Math.round(h / 24)} dias`;
  };
  // Cada número vem com o que ele quer dizer: o painel é lido por gestores, não só pela equipe.
  const tile = (valor, rotulo, explica, destaque = "") =>
    `<div class="painel-numero${destaque ? ` ${destaque}` : ""}"><strong>${esc(valor)}</strong><span class="painel-rotulo">${esc(rotulo)}</span>${explica ? `<span class="small muted">${esc(explica)}</span>` : ""}</div>`;

  function render(d) {
    const a = d.acesso, s = d.seguranca, ia = d.ia, e = d.equipe, t = d.teleconsulta, c = d.continuidade;
    $("painel-acesso").innerHTML = [
      tile(num(a.acolhimentos), "acolhimentos digitais", "sem fila na porta da UBS"),
      tile(num(a.com_ajuda), "com ajuda de familiar ou ACS", "quem não usa celular sozinho também entra"),
      tile(num(a.conversa_guiada), "usaram a conversa guiada", "a IA ajudou a contar o que está sentindo"),
      tile(num(a.barreira_de_acesso), "disseram que não conseguem ir à UBS", "o cuidado foi até a pessoa"),
      tile(num(a.pedido_atendimento_humano), "pediram atendimento humano", "a pessoa sempre pode escolher"),
    ].join("");
    $("painel-equipe").innerHTML = [
      tile(num(e.aguardando_revisao), "aguardando revisão agora", "", e.aguardando_revisao ? "atencao" : ""),
      tile(tempo(e.mediana_min_ate_primeira_acao), "tempo mediano até a 1ª ação da equipe", `em ${num(e.casos_com_acao_da_equipe)} caso(s) já tocados pela equipe`),
    ].join("");
    $("painel-espera").querySelector("tbody").innerHTML = Object.entries(e.espera_por_prioridade).map(([p, v]) =>
      `<tr><th scope="row">${badge(p)}</th><td>${num(v.casos)}</td><td>${v.casos ? tempo(v.mais_antigo_min) : "—"}</td></tr>`).join("");
    $("painel-seguranca").innerHTML = [
      tile(num(s.orientados_192), "orientados a ligar 192 na hora", "sem esperar a IA nem a equipe", s.orientados_192 ? "critico" : ""),
      tile(num(s.pergunta_de_alarme_refeita_na_conversa), "perguntas de alarme refeitas na conversa", "a IA percebeu um sinal e refez a pergunta fixa"),
      tile(num(s.respostas_da_ia_bloqueadas), "respostas da IA bloqueadas pelo filtro", "dose, diagnóstico ou promessa nunca chegam ao paciente"),
      tile(s.auditoria_integra ? "Íntegra" : "ALTERADA", "cadeia de auditoria", "cada decisão fica registrada com hash", s.auditoria_integra ? "" : "critico"),
    ].join("");
    $("painel-ia").innerHTML = [
      tile(num(ia.ia_subiu_prioridade), "casos em que a IA subiu a prioridade", "o formulário sozinho deixaria mais abaixo na fila"),
      tile(num(ia.imediatos_que_so_o_formulario_nao_veria), "urgências que só o formulário não pegaria", "achadas no relato, com a frase do paciente como evidência", ia.imediatos_que_so_o_formulario_nao_veria ? "critico" : ""),
      tile(num(ia.humano_baixou_com_justificativa), "prioridades baixadas por profissional", "sempre com justificativa registrada"),
      tile(num(ia.humano_subiu), "prioridades subidas por profissional", "a decisão final é da equipe"),
      tile(num(ia.duvidas_respondidas_no_link), "dúvidas respondidas no link", "só com o texto que o médico aprovou"),
      tile(num(ia.ia_indisponivel_revisao_manual), "casos com IA fora do ar", "foram para revisão manual, sem perder o caso"),
    ].join("");
    $("painel-tele").innerHTML = [
      tile(num(t.elegiveis), "elegíveis para teleconsulta", "regra dos 180 dias do CFM"),
      tile(num(t.salas_abertas), "salas de vídeo abertas", "vídeo da própria UBS, sem app"),
      tile(num(t.orientacoes_publicadas), "orientações aprovadas e publicadas", "o médico aprova cada versão"),
      tile(num(t.orientacoes_lidas_pelo_paciente), "orientações lidas pelo paciente", "abertas no link do atendimento"),
    ].join("");
    const ck = c.checkins;
    $("painel-continuidade").innerHTML = [
      tile(num(c.checkins_agendados), "check-ins combinados", "a equipe marca quando volta a perguntar"),
      tile(`${num(ck.melhorou)} · ${num(ck.igual)} · ${num(ck.piorou)}`, "melhorou · igual · piorou", "respostas dos check-ins"),
      tile(num(c.piora_voltou_para_fila), "pioras que voltaram para a fila", "como prioritário, no mesmo dia", c.piora_voltou_para_fila ? "atencao" : ""),
      tile(num(c.busca_ativa_pendente), "buscas ativas pelo ACS", "silêncio não é melhora", c.busca_ativa_pendente ? "atencao" : ""),
      tile(num(c.links_abertos_pelo_paciente), "pacientes que abriram o link", "acompanhamento depois da consulta"),
    ].join("");
  }

  async function carregar() {
    const botao = $("painel-atualizar");
    botao.disabled = true;
    try {
      const d = await api("/api/painel");
      render(d);
      const desde = new Date(d.desde), agora = new Date(d.gerado_em);
      $("painel-periodo").textContent = `Desde ${desde.toLocaleString("pt-BR")} · atualizado às ${agora.toLocaleTimeString("pt-BR")}`;
      feedback("painel-mensagem", d.acesso.acolhimentos ? "" : "Ainda não há acolhimentos. Crie casos de exemplo na página inicial.");
    } catch (error) { feedback("painel-mensagem", error.message, "error"); }
    finally { botao.disabled = false; }
  }

  $("painel-atualizar").addEventListener("click", carregar);
  const timer = setInterval(() => { if (!document.hidden) carregar(); }, 30000);
  window.addEventListener("pagehide", () => clearInterval(timer), { once: true });
  await carregar();
};
