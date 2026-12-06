/* AcolheAPS — JS compartilhado, sem dependências. Somente dados sintéticos. */
(() => {
  "use strict";

  const $ = (id) => document.getElementById(id);
  const page = document.body.dataset.page;
  const patientPage = page === "paciente" || page === "cuidado" || page === "inicio";
  // Link do paciente (sem conta): token do atendimento, guardado só neste aparelho.
  const EPISODIO_KEY = "acolhe_episodio";
  // Sem armazenamento (aba anônima restrita, política do aparelho), o token do link fica só na memória desta página.
  let episodioMemoria = "";
  const lembrarEpisodio = token => { episodioMemoria = token || ""; };
  // O link aberto agora (memória) vale mais que um link antigo guardado no aparelho (ex.: link novo recebido por e-mail).
  const episodio = () => { try { return episodioMemoria || localStorage.getItem(EPISODIO_KEY); } catch { return episodioMemoria; } };
  const priorities = ["imediato", "prioritario", "no_dia", "programado"];
  const queueCategories = ["imediato", "prioritario", "no_dia", "programado", "atendido"];
  const priorityLabels = { imediato: "Imediato", prioritario: "Prioritário", no_dia: "No dia", programado: "Programado", atendido: "Atendido" };
  const queueClass = (item) => (item?.status === "concluido" ? "atendido" : item?.prioridade);
  const places = { samu_upa: "SAMU / UPA", presencial_ubs: "Presencial na UBS", teleconsulta: "Teleconsulta", agendamento: "Agendamento" };
  const authors = { paciente: "A própria pessoa", familiar: "Familiar", acs: "ACS" };
  const roleLabels = {
    paciente: "A própria pessoa",
    familiar: "Familiar/acompanhante",
    acompanhante: "Familiar/acompanhante",
    acs: "ACS",
    enfermeiro: "Enfermagem",
    medico: "Médico(a)",
    equipe: "Equipe",
    sistema: "Sistema"
  };
  const roleLabel = (value) => roleLabels[String(value || "").trim().toLowerCase()] || (value ? String(value) : "Não informado");
  const states = { presente: "Presente", negado: "Negado", nao_informado: "Não informado", contraditorio: "Contraditório" };
  const statuses = { encontrado: "Encontrado", ausente: "Ausente", incerto: "Incerto · revisar", sem_evidencia: "IA afirmou sem evidência: bloqueado" };
  const checkins = { melhorou: "Melhorou", igual: "Igual", piorou: "Piorou", barreira: "Barreira", sem_resposta: "Sem resposta" };
  const actions = {
    volta_para_fila_prioritario: "Retorno à fila: prioridade ao menos prioritária. Abra a fila para revisão.",
    tarefa_ACS: "Tarefa criada para o ACS verificar a barreira de acesso.",
    pendencia_busca_ativa: "Pendência de busca ativa registrada para a equipe.",
    segue_acompanhamento: "Segue em acompanhamento pela equipe."
  };
  const auditLabels = {
    conversa_pergunta_fixa_refeita: "Conversa citou um sinal: pergunta fixa refeita", conversa_resposta_bloqueada: "Resposta da IA bloqueada pelo filtro de segurança",
    duvida_paciente: "Paciente tirou dúvida sobre a orientação",
    acolhimento: "Acolhimento registrado", reclassificacao: "Prioridade revisada pelo profissional", checkin: "Check-in registrado",
    atendimento_concluido: "Atendimento concluído (classificado como Atendido)",
    aviso_email_enviado: "Aviso de atendimento enviado por e-mail",
    orientacao_email_enviado: "Link das orientações enviado por e-mail",
    sala_link_gerado: "Link pessoal da teleconsulta gerado",
    consulta_interrompida: "Teleconsulta interrompida",
    avaliacao_paciente_recebida: "Avaliação de facilidade registrada pelo paciente",
    medicao_registrada: "Aferição longitudinal registrada pelo paciente",
    plano_cuidado_gerado: "Rascunho de plano de cuidado gerado",
    plano_cuidado_aprovado: "Plano de cuidado aprovado pelo profissional",
    plano_tarefa_atualizada: "Progresso de tarefa do plano atualizado pelo paciente",
    transcricao_consentida: "Concordância com a transcrição registrada", transcricao_recusada: "Transcrição recusada; uso de notas manuais",
    rascunho_gerado: "Rascunho de orientações gerado", descarte_transcricao: "Transcrição integral descartada pela aplicação",
    rascunho_aberto: "Rascunho aberto para revisão", rascunho_editado: "Rascunho editado e nova versão registrada",
    aprovacao_invalidada: "Aprovação anterior invalidada pela edição",
    confirmacao_reforcada_apresentada: "Confirmação reforçada apresentada",
    confirmacao_reforcada_cancelada: "Confirmação reforçada não concluída",
    aprovacao: "Versão aprovada pelo profissional", envio_tentativa: "Tentativa de envio das orientações",
    envio_sucesso: "Envio das orientações concluído", envio_falha: "Falha no envio das orientações",
    descarte_trechos: "Trechos de origem descartados pela aplicação",
    fato_confirmar: "Fato confirmado", fato_corrigir: "Fato corrigido", fato_nao_sei: "Fato marcado como não sei", fato_pendente: "Fato deixado pendente",
    acolhimento_relato_lido: "Relato lido pela IA (segundo plano)", barreira_acesso: "Paciente informou que não consegue ir à UBS",
    checkin_agendado: "Retorno agendado", login: "Entrada da equipe", ner_indisponivel: "Detector automático de nomes indisponível (usando máscara básica)",
    orientacao_publicada: "Orientações publicadas no link do paciente", orientacao_vista: "Paciente abriu as orientações",
    link_paciente_aberto: "Paciente abriu o link do atendimento", sala_video_aberta: "Sala de vídeo aberta pelo médico",
    sala_video_encerrada: "Sala de vídeo encerrada", transcricao_local: "Áudio transcrito no computador da UBS e descartado",
    lembrete_ativado: "Paciente ligou avisos no celular", lembrete_desativado: "Paciente desligou avisos no celular",
    lembrete_enviado: "Lembrete enviado ao celular do paciente",
    exportacao_pec: "Exportação gerada para o PEC",
    exportacao_fhir: "Exportação estruturada (FHIR) gerada",
    acolhimento_relato_interrompido: "Leitura do relato interrompida (revisão manual necessária)",
    video_sinal: "Sinalização da chamada de vídeo",
    sala_espera_entrou: "Paciente entrou na sala de espera da teleconsulta",
    paciente_admitido: "Médico admitiu paciente na sala de vídeo",
    consulta_concordancia: "Concordância da transcrição na videochamada",
    consulta_gravacao_iniciada: "Gravação temporária da consulta iniciada",
    consulta_encerrada: "Consulta por vídeo encerrada",
    consulta_processada: "Transcrição e rascunhos da consulta concluídos",
    consulta_pipeline_erro: "Falha ao processar áudio da consulta",
    transcricao_local_falha: "Falha na transcrição local da consulta",
    resumo_consulta_gerado: "Resumo da consulta gerado para o médico",
    resumo_consulta_salvo: "Resumo da consulta editado pelo médico",
    diagnostico_territorio_gerado: "Rascunho de diagnóstico do território gerado",
    diagnostico_territorio_editado: "Diagnóstico do território editado pelo gestor",
    diagnostico_territorio_aprovacao_invalidada: "Aprovação do diagnóstico territorial invalidada pela edição",
    diagnostico_territorio_aprovado: "Diagnóstico do território aprovado pelo gestor",
    diagnostico_territorio_publicado: "Diagnóstico do território publicado para a equipe da UBS"
  };
  const esc = (value) => String(value ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const display = (value) => value == null || value === "" ? "Não informado" : typeof value === "object" ? JSON.stringify(value) : String(value);
  const priorityName = (value) => priorityLabels[value] || "Não informada";
  const badge = (value) => `<span class="badge ${queueCategories.includes(value) ? value : ""}">${esc(priorityName(value))}</span>`;
  const caseURL = (screen, id) => `${screen}.html?id=${encodeURIComponent(id)}`;
  const dateText = (value) => {
    const date = new Date(value);
    return value && !Number.isNaN(date.getTime()) ? date.toLocaleString("pt-BR", { dateStyle: "short", timeStyle: "short" }) : "Data não informada";
  };
  function feedback(id, text, type = "") {
    const node = $(id);
    if (!node) return;
    node.textContent = text;
    node.className = `feedback ${type}`;
  }
  function waitText(created) {
    const elapsed = Date.now() - new Date(created).getTime();
    if (!Number.isFinite(elapsed)) return "Tempo não informado";
    const minutes = Math.max(0, Math.floor(elapsed / 60000));
    if (minutes < 1) return "Chegou agora";
    if (minutes < 60) return `${minutes} min de espera`;
    const hours = Math.floor(minutes / 60);
    return hours < 24 ? `${hours} h ${minutes % 60} min de espera` : `${Math.floor(hours / 24)} dia(s) de espera`;
  }
  const alarmNames = {
    dor_peito: "dor ou aperto no peito",
    falta_ar: "falta de ar",
    boca_torta_fraqueza_fala: "boca torta, fraqueza de um lado ou fala enrolada",
    visao_alterada: "alteração repentina da visão",
    desmaio_confusao: "desmaio ou confusão"
  };
  const priorityQuestionNames = {
    dor_cabeca_subita_forte: "dor de cabeça súbita forte",
    gestacao: "gestação",
    urina_inchaco: "sangue na urina, pouca urina ou inchaço súbito",
    palpitacao_tontura: "coração disparado ou tontura forte ao levantar"
  };
  const ruleNames = {
    alarme_nao_respondido: "Perguntas de alarme sem resposta",
    dor_cabeca_subita_forte: "Dor de cabeça súbita e forte",
    cefaleia_subita_com_risco: "Dor de cabeça súbita com pressão elevada ou risco cardiovascular alto",
    gestacao: "Gestação ou suspeita de gestação",
    urina_inchaco: "Mudança na urina ou inchaço repentino",
    palpitacao_tontura: "Coração disparado ou tontura forte ao levantar",
    pa_muito_alta: "Pressão arterial muito alta",
    pa_alta: "Pressão arterial alta",
    pa_elevada_com_sintoma: "Pressão arterial elevada com sintomas",
    pa_baixa: "Pressão arterial baixa",
    sem_remedio: "Sem o remédio da pressão",
    medicao_domiciliar: "Aferição de pressão em casa fora da faixa",
    relato_nao_lido: "Relato precisa de leitura pela equipe",
    presencial_180d: "Intervalo desde a última consulta presencial",
    barreira_presencial_180d: "Barreira de acesso com necessidade de consulta presencial"
  };
  // Mesma lista clínica usada no verificador de orientações (base/app/orientacoes.py) para identificar remédios citados no relato mascarado.
  const knownMedicines = [
    "losartana", "enalapril", "captopril", "lisinopril", "ramipril", "valsartana", "olmesartana", "candesartana",
    "telmisartana", "hidroclorotiazida", "clortalidona", "indapamida", "furosemida", "espironolactona",
    "anlodipino", "nifedipino", "diltiazem", "verapamil", "atenolol", "propranolol", "metoprolol", "carvedilol",
    "bisoprolol", "nebivolol", "metildopa", "clonidina", "hidralazina", "metformina", "glibenclamida", "gliclazida",
    "insulina", "sinvastatina", "atorvastatina", "rosuvastatina", "aas", "acido acetilsalicilico", "clopidogrel",
    "varfarina", "dipirona", "paracetamol", "ibuprofeno", "diclofenaco", "nimesulida", "omeprazol"
  ];
  const formAnswerLabels = { sim: "Sim", nao: "Não", nao_sei: "Não sei" };
  const allSignalNames = { ...alarmNames, ...priorityQuestionNames };
  const reportFieldOrder = ["motivo", "pa_no_texto", "sem_remedio", "barreira", "pedido_dose", "sintoma_leve", "fora_escopo"];
  const capitalize = (text = "") => {
    const clean = String(text || "").trim();
    return clean ? clean[0].toLocaleUpperCase("pt-BR") + clean.slice(1) : "";
  };
  function normalizeFormAnswer(raw) {
    const clean = String(raw || "").trim().toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "");
    if (clean === "sim") return "sim";
    if (clean === "nao") return "nao";
    if (clean === "nao_sei" || clean === "nao sei") return "nao_sei";
    return "";
  }
  // Cruza a resposta do formulário com o que foi (ou não) citado no relato para um sinal de alarme ou prioridade.
  function analyzeSignalSource(id, item, field, fieldIndex = -1) {
    const entrada = item?.entrada || {};
    const rawForm = normalizeFormAnswer(entrada.alarmes?.[id]);
    const formNorm = rawForm || (id === "gestacao" && entrada.gestante === true ? "sim" : "");
    const formLabel = formNorm ? (formAnswerLabels[formNorm] || formNorm) : "Não respondido";
    const isImmediate = Object.hasOwn(alarmNames, id);
    const shortName = allSignalNames[id] || field?.rotulo || id.replaceAll("_", " ");
    const label = field?.rotulo || capitalize(shortName);
    const hasExtraction = Boolean(item?.extracao);
    const isBlocked = field?.status === "sem_evidencia";
    const normVal = typeof field?.valor === "string" ? field.valor.trim().toLowerCase() : "";
    const isPresent = !isBlocked && normVal === "presente";
    const isNegated = !isBlocked && normVal === "negado";
    const isUncertain = !isBlocked && (field?.status === "incerto" || normVal === "contraditorio");
    const hasMention = Boolean(field && (isBlocked || isPresent || isNegated || isUncertain || (field.status === "encontrado" && normVal && normVal !== "nao_informado") || field.evidencia));
    const corrected = item?.campos_corrigidos?.[id] || null;
    const proposed = String(field?.valor_proposto_pelo_modelo || "").trim().toLowerCase();

    const contradictsForm = (formNorm === "nao" && isPresent) || (formNorm === "sim" && isNegated);
    const uncertainDivergence = (formNorm === "nao" && (isUncertain || (isBlocked && proposed === "presente"))) || (formNorm === "sim" && isUncertain);
    const hasDivergence = contradictsForm || uncertainDivergence;

    let divergenceTitle = "";
    let divergenceDetail = "";
    if (formNorm === "nao" && isPresent) {
      divergenceTitle = "O relato contradiz o formulário: confira";
      divergenceDetail = "O formulário marcou Não, mas o relato cita este sinal.";
    } else if (formNorm === "sim" && isNegated) {
      divergenceTitle = "O relato contradiz o formulário: confira";
      divergenceDetail = "O formulário marcou Sim, mas o relato nega este sinal. Confirme com a pessoa antes de baixar a prioridade.";
    } else if (formNorm === "nao" && isUncertain) {
      divergenceTitle = "O relato contradiz o formulário: confira";
      divergenceDetail = "O formulário marcou Não, mas o relato traz dúvida sobre este sinal.";
    } else if (formNorm === "nao" && isBlocked && proposed === "presente") {
      divergenceTitle = "Sugestão da IA diverge do formulário: confira";
      divergenceDetail = "A IA sugeriu este sinal sem trecho literal no relato, enquanto o formulário marcou Não (sugestão bloqueada).";
    } else if (formNorm === "sim" && isUncertain) {
      divergenceTitle = "Relato ambíguo com formulário marcado Sim: confira";
      divergenceDetail = "O formulário marcou Sim e o relato ficou incerto.";
    }

    let relatoLabel = "não citado";
    if (!hasExtraction) relatoLabel = "não lido automaticamente";
    else if (isBlocked) relatoLabel = `IA sugeriu “${states[proposed] || display(field.valor_proposto_pelo_modelo)}” sem trecho literal (bloqueado)`;
    else if (hasMention) {
      relatoLabel = isPresent ? "Presente" : isNegated ? "Negado" : isUncertain ? "Ambíguo · revisar" : (states[normVal] || display(field.valor));
    }

    const isNegatedAndUnmentioned = formNorm === "nao" && !hasMention && !corrected;
    return {
      id, field, fieldIndex, label, shortName, isImmediate,
      formNorm, formLabel, hasExtraction, isBlocked, isPresent, isNegated, isUncertain,
      hasMention, corrected, contradictsForm, uncertainDivergence, hasDivergence,
      divergenceTitle, divergenceDetail, relatoLabel, isNegatedAndUnmentioned
    };
  }
  function buildExtractedFieldsView(item) {
    const extraction = item?.extracao;
    const fields = extraction?.campos || [];
    const fieldsById = new Map();
    fields.forEach((field, index) => { if (field?.id) fieldsById.set(field.id, { field, index }); });
    const correctedMap = item?.campos_corrigidos || {};
    const warnHTML = iaWarning(item);

    // 1) Campos do relato que acrescentam informação (mostrados primeiro).
    const nonSignalEntries = fields
      .map((field, index) => ({ field, index }))
      .filter(({ field }) => field && !Object.hasOwn(allSignalNames, field.id));
    nonSignalEntries.sort((a, b) => {
      const ra = reportFieldOrder.indexOf(a.field.id);
      const rb = reportFieldOrder.indexOf(b.field.id);
      return (ra === -1 ? 99 : ra) - (rb === -1 ? 99 : rb);
    });

    const reportFindings = [];
    const unmentionedOthers = [];
    for (const { field, index } of nonSignalEntries) {
      const isBlocked = field.status === "sem_evidencia";
      const isUncertain = field.status === "incerto" || field.valor === "contraditorio";
      const hasVal = field.valor != null && field.valor !== "" && field.valor !== "nao_informado";
      const corr = correctedMap[field.id] || null;
      const relevant = isBlocked || isUncertain || Boolean(field.evidencia) || (field.status === "encontrado" && hasVal) || Boolean(corr);
      if (!relevant) {
        unmentionedOthers.push({ label: field.rotulo || field.id, note: "Não citado no relato" });
        continue;
      }
      const statusClass = isBlocked ? "sem_evidencia" : isUncertain ? "incerto" : "encontrado";
      const statusText = isBlocked ? "Sem trecho literal · bloqueado" : isUncertain ? "Incerto · revisar" : "Citado no relato";
      const valText = states[field.valor] || display(field.valor);
      const bodyHTML = isBlocked
        ? `<p class="small">A IA sugeriu “${esc(states[field.valor_proposto_pelo_modelo] || display(field.valor_proposto_pelo_modelo))}” sem trecho literal no relato. Sugestão bloqueada.</p>`
        : `<p class="field-value"><strong>No relato:</strong> ${esc(valText)}</p>${field.evidencia ? `<button type="button" class="text-button" data-evidence-index="${index}" aria-pressed="false">Ver no relato: “${esc(field.evidencia)}”</button>` : '<p class="small muted">Sem trecho literal posicionado no relato.</p>'}`;
      const corrHTML = corr ? `<p class="small"><strong>Correção registrada:</strong> ${esc(states[corr.valor] || display(corr.valor))}</p>` : "";
      reportFindings.push(`<article class="field-card${isBlocked ? " blocked" : isUncertain ? " attention" : ""}" id="campo-${index}"><div class="field-card-head"><h5>${esc(field.rotulo || field.id)}</h5><span class="field-status ${statusClass}">${esc(statusText)}</span></div>${bodyHTML}${corrHTML}</article>`);
    }

    // 2) Sinais de alarme e prioridade: cruzar formulário + relato.
    const signalOrder = Object.keys(allSignalNames);
    const signalHighlights = [];
    const negatedUnmentioned = [];
    let divergenceCount = 0;
    let blockedCount = fields.filter((f) => f?.status === "sem_evidencia").length;

    for (const id of signalOrder) {
      const entry = fieldsById.get(id);
      const info = analyzeSignalSource(id, item, entry?.field || null, entry ? entry.index : -1);
      if (info.hasDivergence) divergenceCount++;
      if (info.isNegatedAndUnmentioned) {
        negatedUnmentioned.push(info);
        continue;
      }
      // Pergunta de prioridade não presente no formulário (ex.: demo simplificada) e não citada no relato vai para "outros não citados".
      if (!info.isImmediate && !info.formNorm && !info.hasMention && !info.corrected) {
        unmentionedOthers.push({ label: info.label, note: "Formulário: não respondido · No relato: não citado" });
        continue;
      }
      const rank = info.contradictsForm ? 0
        : info.isBlocked ? 1
        : info.uncertainDivergence ? 2
        : (info.formNorm === "sim" || info.isPresent) ? 3
        : (info.formNorm === "nao_sei" || info.isUncertain || !info.formNorm) ? 4
        : 5;
      const cardClass = info.contradictsForm ? " divergent"
        : info.isBlocked ? " blocked"
        : (info.uncertainDivergence || info.formNorm === "sim" || info.isPresent || info.formNorm === "nao_sei" || !info.formNorm) ? " attention"
        : "";
      const [statusClass, statusText] = info.contradictsForm
        ? ["divergent", "Contradiz o formulário"]
        : info.isBlocked
          ? ["sem_evidencia", "Sem trecho literal · bloqueado"]
          : info.uncertainDivergence
            ? ["incerto", "Divergência incerta · revisar"]
            : (info.formNorm === "sim" || info.isPresent)
              ? ["critico", info.formNorm === "sim" && info.isPresent ? "Sim · formulário e relato" : info.formNorm === "sim" ? "Sim no formulário" : "Citado no relato"]
              : info.formNorm === "nao_sei"
                ? ["incerto", "Não sei · confirmar"]
                : info.isUncertain
                  ? ["incerto", "Relato ambíguo · revisar"]
                  : !info.formNorm
                    ? ["incerto", "Sem resposta · confirmar"]
                    : ["encontrado", "Negado · citado no relato"];
      const alertHTML = info.hasDivergence
        ? `<p class="field-divergence-alert"><strong>${esc(info.divergenceTitle)}.</strong> ${esc(info.divergenceDetail)}</p>`
        : "";
      const evButtonHTML = info.field && !info.isBlocked && info.field.evidencia && info.fieldIndex >= 0
        ? `<button type="button" class="text-button" data-evidence-index="${info.fieldIndex}" aria-pressed="false">Ver no relato: “${esc(info.field.evidencia)}”</button>`
        : "";
      const corrHTML = info.corrected
        ? `<p class="small"><strong>Correção registrada:</strong> ${esc(states[info.corrected.valor] || display(info.corrected.valor))}</p>`
        : "";
      const cardId = info.fieldIndex >= 0 ? ` id="campo-${info.fieldIndex}"` : "";
      signalHighlights.push({
        rank,
        html: `<article class="field-card${cardClass}"${cardId}><div class="field-card-head"><h5>${esc(info.label)}</h5><span class="field-status ${statusClass}">${esc(statusText)}</span></div>${alertHTML}<div class="field-sources"><p class="field-source-line"><strong>Formulário:</strong> ${esc(info.formLabel)}</p><p class="field-source-line"><strong>No relato:</strong> ${esc(info.relatoLabel)}</p></div>${evButtonHTML}${corrHTML}</article>`
      });
    }
    signalHighlights.sort((a, b) => a.rank - b.rank);

    const sections = [];
    if (warnHTML) sections.push(warnHTML);
    if (!extraction) {
      sections.push('<p class="small muted">A leitura automática do relato não foi feita neste caso. A revisão segue com as respostas do formulário.</p>');
    }
    if (reportFindings.length) {
      sections.push(`<div class="field-group"><h4 class="field-group-title">Informações trazidas pelo relato (${reportFindings.length})</h4>${reportFindings.join("")}</div>`);
    }
    if (signalHighlights.length) {
      sections.push(`<div class="field-group"><h4 class="field-group-title">Sinais de alarme e prioridade para conferir (${signalHighlights.length})</h4>${signalHighlights.map((s) => s.html).join("")}</div>`);
    }
    if (negatedUnmentioned.length) {
      const names = negatedUnmentioned.map((s) => s.shortName).join(", ");
      sections.push(`<details class="field-collapsed" data-collapsed-alarms="true"><summary>Sinais de alarme respondidos "Não" no formulário e não citados no relato (${negatedUnmentioned.length}): ${esc(names)}</summary><ul class="field-collapsed-list">${negatedUnmentioned.map((s) => `<li><strong>${esc(s.label)}</strong> — Formulário: Não · No relato: ${esc(s.relatoLabel)}</li>`).join("")}</ul></details>`);
    }
    if (unmentionedOthers.length) {
      const names = unmentionedOthers.map((o) => o.label).join(", ");
      sections.push(`<details class="field-collapsed" data-collapsed-others="true"><summary>Outros pontos não citados no relato (${unmentionedOthers.length}): ${esc(names)}</summary><ul class="field-collapsed-list">${unmentionedOthers.map((o) => `<li><strong>${esc(o.label)}</strong> — ${esc(o.note)}</li>`).join("")}</ul></details>`);
    }
    if (!sections.length) {
      sections.push('<p class="muted">Nenhum campo extraído. A revisão segue com as respostas do formulário.</p>');
    }

    const summaryBits = [];
    if (reportFindings.length) summaryBits.push(`${reportFindings.length} achado(s) no relato`);
    if (signalHighlights.length) summaryBits.push(`${signalHighlights.length} sinal(is) para conferir`);
    if (negatedUnmentioned.length) summaryBits.push(`${negatedUnmentioned.length} respondido(s) "Não"`);
    if (!extraction && !summaryBits.length) summaryBits.push("sem leitura automática do relato");
    let summaryHTML = summaryBits.length ? `<span class="small muted">(${esc(summaryBits.join(" · "))})</span>` : "";
    if (divergenceCount > 0) summaryHTML += ` <span class="rpc-tag critico">O relato contradiz o formulário (${divergenceCount})</span>`;
    else if (blockedCount > 0) summaryHTML += ` <span class="rpc-tag atencao">${blockedCount} sem trecho literal</span>`;
    else if (item?.erro_ia) summaryHTML += ' <span class="rpc-tag atencao">Revisão manual do relato</span>';

    return { html: sections.join(""), summaryHTML, divergenceCount };
  }
  function reasonEvidence(m, item) {
    if (!m || !item) return "";
    const id = (m.regra || "").replace(/^(alarme|duvida)_/, "");
    const fields = item.extracao?.campos || [];
    const field = item.campos_corrigidos?.[id] || fields.find(f => f.id === id || (/^pa_/.test(id) && f.id === "pa_no_texto"));
    const form = item.entrada?.alarmes?.[id];
    if (m.fonte?.startsWith("formulário") && form) return `Resposta do formulário: ${formAnswerLabels[form] || form}`;
    if (field?.status !== "sem_evidencia" && field?.evidencia) return field.evidencia;
    if (form) return `Resposta do formulário: ${formAnswerLabels[form] || form}`;
    if (id === "presencial_180d" || id === "barreira_presencial_180d") return `Dias desde presencial: ${display(item.entrada?.dias_desde_presencial)}`;
    if (/^pa_/.test(id) && item.entrada?.pa_referida) return `PA no formulário: ${item.entrada.pa_referida}`;
    return "Sem trecho literal associado; confira a fonte informada.";
  }
  function ruleName(rule = "") {
    if (Object.hasOwn(ruleNames, rule)) return ruleNames[rule];
    const [prefix, ...parts] = rule.split("_");
    const alarm = alarmNames[parts.join("_")];
    if (alarm && prefix === "duvida") return `Dúvida sobre ${alarm}`;
    if (alarm && prefix === "alarme") return `Sinal de alarme: ${alarm}`;
    return "Critério de prioridade";
  }
  // Todo texto externo inserido em HTML passa por esc(); relatos nunca viram HTML executável.
  function reasonsHTML(reasons = [], item) {
    if (!reasons.length) return '<p class="small muted">Sem outros motivos além do formulário.</p>';
    if (item) return `<div class="reason-chain">${reasons.map(m => {
      const id = (m.regra || "").replace(/^(alarme|duvida)_/, "");
      const field = (item.extracao?.campos || []).find(f => f.id === id || (/^pa_/.test(id) && f.id === "pa_no_texto"));
      const evidence = reasonEvidence(m, item);
      return `<details><summary>${esc(ruleName(m.regra))} ${badge(m.nivel)}</summary><dl class="data-list"><div><dt>Dado</dt><dd>${esc(m.detalhe || display(field?.valor))}</dd></div><div><dt>Regra</dt><dd>${esc(ruleName(m.regra))}</dd></div><div><dt>Fonte</dt><dd>${esc(m.fonte || "Não informada")}${/(p\.\s*\d|art\.)/.test(m.fonte || "") ? "" : ' <span class="small muted">(sem página citada)</span>'}</dd></div><div><dt>Trecho</dt><dd>${esc(evidence)}</dd></div></dl></details>`;
    }).join("")}</div>`;
    return `<ul class="reasons">${reasons.map(m => `<li><strong>${esc(ruleName(m.regra))}</strong>${m.detalhe ? `<br>${esc(m.detalhe)}` : ""}<span class="source">${esc(priorityName(m.nivel))} · Fonte: ${esc(m.fonte || "não informada")}</span></li>`).join("")}</ul>`;
  }
  function rpcEvidenceHTML(evidence, label = "Evidência") {
    const clean = String(evidence || "").trim();
    if (!clean) return "";
    return `<details class="rpc-ev"><summary class="rpc-ev-trigger" data-tip="${esc(clean)}">${esc(label)}</summary><p class="rpc-ev-text">${esc(clean)}</p></details>`;
  }
  function formatMedicineName(name) {
    const low = String(name || "").trim().toLowerCase();
    if (low === "aas") return "AAS";
    if (low === "acido acetilsalicilico") return "Ácido acetilsalicílico";
    return low ? low[0].toLocaleUpperCase("pt-BR") + low.slice(1) : "";
  }
  function extractMedicines(item) {
    const apiList = Array.isArray(item?.remedios_citados) ? item.remedios_citados : Array.isArray(item?.remedios) ? item.remedios : null;
    if (apiList && apiList.length) {
      return apiList.map(entry => typeof entry === "string"
        ? { nome: formatMedicineName(entry), evidencia: "Citado no relato do caso." }
        : { nome: formatMedicineName(entry.nome || entry.remedio || ""), evidencia: entry.evidencia || "Citado no relato do caso." }
      ).filter(entry => entry.nome);
    }
    const raw = String(item?.relato_mascarado ?? item?.extracao?.texto ?? "");
    if (!raw) return [];
    let folded = "";
    const map = [];
    for (let i = 0; i < raw.length; i++) {
      const ch = raw[i].normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
      for (let k = 0; k < ch.length; k++) { folded += ch[k]; map.push(i); }
    }
    const found = [];
    for (const med of knownMedicines) {
      const rx = new RegExp(`(?:^|[^a-z])(${med.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")})(?=$|[^a-z])`, "i");
      const m = rx.exec(folded);
      if (!m) continue;
      const startFold = m.index + (m[0].length - m[1].length);
      const endFold = startFold + m[1].length - 1;
      const rawStart = map[startFold] ?? 0;
      const rawEnd = (map[endFold] ?? rawStart) + 1;
      const sliceStart = Math.max(0, rawStart - 40);
      const sliceEnd = Math.min(raw.length, rawEnd + 45);
      const snippet = `${sliceStart > 0 ? "…" : ""}${raw.slice(sliceStart, sliceEnd).trim()}${sliceEnd < raw.length ? "…" : ""}`;
      found.push({ nome: formatMedicineName(med), evidencia: `Trecho do relato: “${snippet}”` });
    }
    return found;
  }
  // Identificação do episódio: só a equipe vê (a IA nunca recebe nome, idade ou contato).
  // O aviso por e-mail envia pelo servidor apenas o link pessoal (sem texto clínico); o WhatsApp abre o app local.
  function identificacaoHTML(id, item) {
    if (!id) return '<p class="small muted">Sem cadastro de identificação neste caso (demonstração ou preenchimento sem identificação).</p>';
    const nascDate = id.nascimento ? new Date(`${id.nascimento}T12:00:00`) : null;
    const nasc = nascDate && !Number.isNaN(nascDate.getTime()) ? nascDate.toLocaleDateString("pt-BR") : "";
    const texto = "Olá! Aqui é a equipe da sua UBS. Recebemos o seu acolhimento pelo AcolheAPS e queremos falar com você sobre o atendimento.";
    const celularDigitos = String(id.celular || "").replace(/\D/g, "").replace(/^55(?=\d{10,11}$)/, "");
    const prefZap = id.canal === "whatsapp";
    const prefMail = id.canal === "email";
    const nomeAria = id.nome ? ` para ${id.nome}` : "";
    const salaAtiva = Boolean(item?.sala_video && item?.decisao?.elegivel_teleconsulta && !item?.decisao?.ligar_192);
    const rotuloEmailBase = salaAtiva ? "Enviar link da teleconsulta por e-mail" : "Enviar aviso por e-mail";
    const zap = celularDigitos
      ? `<a class="button ${prefZap ? "rpc-ident-preferred" : "secondary"}" target="_blank" rel="noopener noreferrer" aria-label="${esc(`Abrir WhatsApp${nomeAria}${prefZap ? " (canal preferido)" : ""} (abre em nova aba)`)}" href="https://wa.me/55${encodeURIComponent(celularDigitos)}?text=${encodeURIComponent(texto)}">${prefZap ? "Abrir WhatsApp (preferido)" : "Abrir WhatsApp"}<span class="sr-only"> (abre em nova aba)</span></a>`
      : "";
    const mail = id.email
      ? `<button type="button" id="btn-enviar-email-aviso" class="button ${prefMail ? "rpc-ident-preferred" : "secondary"}" aria-label="${esc(`${rotuloEmailBase}${nomeAria}${prefMail ? " (canal preferido)" : ""}`)}">${prefMail ? `${rotuloEmailBase} (preferido)` : rotuloEmailBase}</button>`
      : "";
    const contato = [id.celular_formatado, id.email].filter(Boolean).join(" · ");
    const idadeText = id.idade != null ? `${id.idade} anos${nasc ? ` (nasc. ${nasc})` : ""}` : (nasc ? `Nasc. ${nasc}` : "");
    return `<div class="rpc-ident-linha"><strong class="rpc-ident-nome">${esc(id.nome || "Nome não informado")}</strong>${idadeText ? `<span>${esc(idadeText)}</span>` : ""}${id.sexo_rotulo ? `<span>${esc(id.sexo_rotulo)}</span>` : ""}${id.quem_rotulo ? `<span>Preenchido por: ${esc(id.quem_rotulo)}</span>` : ""}</div>`
      + (id.menor_de_idade ? '<p class="warning small"><strong>Menor de 18 anos.</strong> O fluxo foi pensado para adultos: a equipe confere a conduta.</p>' : "")
      + `<div class="rpc-ident-linha">${contato ? `<span>Contato: ${esc(contato)}</span>` : ""}${id.canal_rotulo ? `<span>Prefere: <strong>${esc(id.canal_rotulo)}</strong></span>` : ""}</div>`
      + (zap || mail ? `<div class="rpc-ident-acoes">${zap}${mail}</div>` : "")
      + (mail ? '<p id="rpc-email-mensagem" class="feedback small" role="status" aria-live="polite" hidden></p>' : "")
      // Plano B: sem SMTP (503) ou falha de rede, abre o e-mail do profissional com o mesmo texto genérico, sem link pessoal.
      + (mail ? `<p id="rpc-email-alternativo" class="small" hidden><a class="button secondary" href="mailto:${esc(id.email.split("@").map(encodeURIComponent).join("@"))}?subject=${encodeURIComponent("Sua UBS · atendimento")}&body=${encodeURIComponent(texto)}">Escrever e-mail pelo meu aplicativo</a></p>` : "")
      + '<p class="small muted">Visível só para a equipe. O aviso por e-mail envia pelo servidor só o link pessoal (sem texto clínico); o WhatsApp abre o aplicativo com um texto pronto.</p>';
  }

  // Resumo pré-consulta de 1 tela (teleconsulta.html e caso.html): leitura clínica rápida com evidências, sem diagnóstico.
  function renderPreConsulta(item) {
    const root = $("resumo-pre-consulta");
    if (!root || !item) return;
    const d = item.decisao || {};
    const entrada = item.entrada || {};
    const fields = item.extracao?.campos || [];
    const corrected = item.campos_corrigidos || {};
    const getField = (id) => corrected[id] || fields.find(f => f.id === id) || null;
    const rawText = String(item.relato_mascarado ?? item.extracao?.texto ?? "").trim();
    const who = authors[entrada.quem_preenche || item.quem_preenche] || "não informado";
    root.hidden = false;
    root.className = `panel rpc-panel ${priorities.includes(d.prioridade) ? d.prioridade : ""}`;
    const subBits = [];
    if (page !== "caso") subBits.push(`Caso #${item.id}`);
    if (!item.identificacao) subBits.push(`Preenchido por: ${who}`);
    if (page !== "caso") subBits.push(`Recebido em ${dateText(item.criado)}`);
    subBits.push("Apoio à revisão clínica (sem diagnóstico).");
    $("rpc-subtitulo").textContent = subBits.join(" · ");
    if ($("rpc-identificacao")) {
      $("rpc-identificacao").hidden = false;
      $("rpc-identificacao").className = item.identificacao ? "rpc-ident" : "rpc-ident is-empty";
      $("rpc-identificacao").innerHTML = identificacaoHTML(item.identificacao, item);
      const btnEmail = $("btn-enviar-email-aviso");
      if (btnEmail && item.identificacao?.email) {
        btnEmail.onclick = async () => {
          const msgEl = $("rpc-email-mensagem");
          const textoOriginal = btnEmail.textContent;
          btnEmail.disabled = true;
          btnEmail.textContent = "Enviando e-mail…";
          if (msgEl) { msgEl.hidden = false; msgEl.className = "feedback small"; msgEl.textContent = ""; }
          const alternativo = $("rpc-email-alternativo");
          if (alternativo) alternativo.hidden = true;
          try {
            const r = await api(`/api/acolhe/${encodeURIComponent(item.id)}/email-aviso`, { tipo: "auto" });
            const msg = r.tipo === "teleconsulta"
              ? "Aviso de teleconsulta enviado por e-mail com o link pessoal do atendimento."
              : "Aviso de atendimento enviado por e-mail com o link pessoal.";
            if (msgEl) { msgEl.hidden = false; msgEl.className = "feedback small success"; msgEl.textContent = msg; }
          } catch (err) {
            if (msgEl) {
              msgEl.hidden = false;
              msgEl.className = "feedback small error";
              const semSmtp = err.status === 503 && (!err.message || /configura[cç][aã]o SMTP|ACOLHE_PUBLIC_URL/i.test(err.message));
              msgEl.textContent = semSmtp
                ? "O envio automático de e-mail não está ligado neste servidor. Use o botão abaixo para escrever pelo seu aplicativo de e-mail."
                : err.status === 503
                  ? `${err.message} Você também pode usar o botão abaixo para escrever pelo seu aplicativo de e-mail.`
                  : `Não foi possível enviar o e-mail: ${err.message}`;
            }
            if (alternativo && err.status !== 409) alternativo.hidden = false;
          } finally {
            btnEmail.disabled = false;
            btnEmail.textContent = textoOriginal;
          }
        };
      }
    }

    // 1) Prioridade + motivo principal + eventual reclassificação
    const mainReason = (d.motivos || []).find(m => m.nivel === d.prioridade) || (d.motivos || [])[0];
    const lastReclass = [...(item.historico || [])].reverse().find(h => h.de && h.para);
    const teleTag = d.ligar_192 ? "SAMU 192 · sem teleconsulta" : d.elegivel_teleconsulta ? "Elegível para teleconsulta" : "Atendimento presencial";
    const mainEv = mainReason ? `${reasonEvidence(mainReason, item)}${mainReason.fonte ? ` · Fonte: ${mainReason.fonte}` : ""}` : "";
    $("rpc-prioridade").innerHTML = `<div class="rpc-prio-row">${badge(d.prioridade)}<span class="rpc-tag neutro">${esc(places[d.local] || d.local || "Local a definir")}</span><span class="rpc-tag ${d.ligar_192 ? "critico" : d.elegivel_teleconsulta ? "positivo" : "neutro"}">${esc(teleTag)}</span></div>${mainReason ? `<p class="rpc-main-reason"><strong>Motivo principal:</strong> ${esc(ruleName(mainReason.regra))}${mainReason.detalhe ? ` — ${esc(mainReason.detalhe)}` : ""}</p>${rpcEvidenceHTML(mainEv, "Evidência da prioridade")}` : '<p class="small muted">Sem outros motivos além do formulário.</p>'}${lastReclass ? `<p class="small muted">Reclassificado pela equipe: ${esc(priorityName(lastReclass.de))} → ${esc(priorityName(lastReclass.para))}${lastReclass.papel ? ` (${esc(roleLabel(lastReclass.papel))})` : ""}</p>${lastReclass.justificativa ? rpcEvidenceHTML(lastReclass.justificativa, "Justificativa") : ""}` : ""}`;

    // 3a) Analisa os 9 sinais antes dos alertas para destacar divergências entre formulário e relato também no topo.
    const alarmItems = [];
    let deniedAlarms = 0;
    let relatoContradizFormulario = false;
    const inspectSignal = (id, label, isImmediate) => {
      const info = analyzeSignalSource(id, item, getField(id));
      if (info.formNorm === "nao" && info.isPresent) relatoContradizFormulario = true;
      const evBits = [`Formulário: ${info.formLabel}`];
      if (info.isBlocked) evBits.push(`No relato: ${info.relatoLabel}`);
      else if (info.field?.evidencia) evBits.push(`No relato: “${info.field.evidencia}”`);
      else evBits.push(`No relato: ${info.relatoLabel}`);
      if (info.hasDivergence) evBits.push(`${info.divergenceTitle}.`);
      const ev = evBits.join(" · ");
      if (info.formNorm === "sim" || info.isPresent) {
        const tag = info.formNorm === "nao" && info.isPresent
          ? "Contradiz formulário (form.: Não)"
          : info.formNorm === "sim" && info.isNegated
            ? "Contradiz formulário (form.: Sim)"
            : info.formNorm === "sim" && info.isPresent
              ? "Sim · form. e relato"
              : info.formNorm === "sim" ? "Sim · formulário" : "Citado no relato";
        alarmItems.push({ tone: (isImmediate || info.contradictsForm) ? "critico" : "atencao", tag, label, ev });
      } else if (info.formNorm === "nao_sei" || info.isUncertain || (info.isBlocked && String(info.field?.valor_proposto_pelo_modelo || "").toLowerCase() === "presente") || (isImmediate && !info.formNorm && !info.isNegated)) {
        const tag = info.formNorm === "nao" && info.isUncertain
          ? "Divergência incerta (form.: Não)"
          : info.formNorm === "nao_sei"
            ? "Não sei · formulário"
            : info.isBlocked
              ? "Sem trecho literal · revisar"
              : info.isUncertain
                ? "Relato ambíguo"
                : "Sem resposta · formulário";
        alarmItems.push({ tone: "atencao", tag, label, ev });
      } else if (isImmediate) {
        deniedAlarms++;
      }
    };
    Object.entries(alarmNames).forEach(([id, label]) => inspectSignal(id, label, true));
    Object.entries(priorityQuestionNames).forEach(([id, label]) => inspectSignal(id, label, false));

    // Faixa de alertas clínicos de topo (só exibe quando houver sinal relevante)
    const alertParts = [];
    if (d.ligar_192) alertParts.push('<div class="feedback error"><strong>Sinal de alarme imediato:</strong> orientar SAMU 192 agora. Teleconsulta não se aplica.</div>');
    const iaWarn = iaWarning(item);
    if (iaWarn) alertParts.push(iaWarn);
    const hasAlarmeContradito = (d.avisos || []).some(a => a.tipo === "alarme_contradito");
    const foraDaLinha = (d.avisos || []).find(a => a.tipo === "fora_da_linha");
    const flags = [
      [relatoContradizFormulario, "critico", "O relato contradiz o formulário: confira"],
      [hasAlarmeContradito, "critico", "Alarme contradito entre formulário e relato: confira"],
      [d.risco_alto, "atencao", "Risco cardiovascular alto (referido)"],
      [d.gestante, "critico", "Gestante · presencial obrigatória"],
      [(d.avisos || []).some(a => a.tipo === "pedido_dose_recusado"), "atencao", "Pediu alteração de dose (recusado)"],
      [(d.avisos || []).some(a => a.tipo === "fora_escopo"), "atencao", "Pedido fora do escopo (recepção)"],
      [Boolean(foraDaLinha), "atencao", foraDaLinha?.mensagem || "Fora da linha de cuidado: equipe avalia"],
      [entrada.pedido_humano, "atencao", "Solicitou atendimento humano"]
    ].filter(([show]) => show).map(([, tone, text]) => `<span class="rpc-tag ${tone}">${esc(text)}</span>`).join("");
    if (flags) alertParts.push(`<div class="rpc-flags">${flags}</div>`);
    $("rpc-alertas").innerHTML = alertParts.join("");

    // 2) Motivo do contato
    const motivoField = getField("motivo");
    const sintomaLeve = getField("sintoma_leve");
    let motivoVal = "";
    let motivoEv = "";
    let motivoMuted = false;
    if (motivoField && motivoField.status !== "sem_evidencia" && motivoField.valor && motivoField.valor !== "nao_informado") {
      motivoVal = String(motivoField.valor);
      motivoEv = motivoField.evidencia ? `Trecho do relato: “${motivoField.evidencia}”` : rawText ? `Relato mascarado: “${rawText}”` : "";
    } else if (rawText) {
      motivoVal = rawText.length > 150 ? `${rawText.slice(0, 147)}…` : rawText;
      motivoEv = entrada.pedido_humano
        ? `Relato mascarado (pediu atendimento humano; não lido pela IA): “${rawText}”`
        : `Relato mascarado: “${rawText}”`;
    } else if (entrada.pedido_humano) {
      motivoVal = "Solicitou atendimento humano direto";
      motivoEv = "A pessoa/acompanhante escolheu falar com a equipe sem preencher o relato.";
    } else {
      motivoVal = "Não informado no acolhimento";
      motivoMuted = true;
    }
    const leveHTML = sintomaLeve && sintomaLeve.status !== "sem_evidencia" && sintomaLeve.valor && sintomaLeve.valor !== "nao_informado"
      ? `<p class="small">Sintoma leve referido: ${esc(sintomaLeve.valor)}</p>${rpcEvidenceHTML(sintomaLeve.evidencia ? `Relato: “${sintomaLeve.evidencia}”` : "", "Evidência")}`
      : "";
    $("rpc-motivo").innerHTML = `<h3>Motivo do contato</h3><p class="rpc-value${motivoMuted ? " muted" : ""}">${esc(motivoVal)}</p>${rpcEvidenceHTML(motivoEv, "Evidência")}${leveHTML}`;

    // 3b) Renderização dos sinais de alarme
    const totalImmediate = Object.keys(alarmNames).length;
    $("rpc-alarmes").innerHTML = `<h3>Sinais de alarme (formulário × relato)</h3>${alarmItems.length
      ? `<ul class="rpc-list">${alarmItems.map(a => `<li><span class="rpc-tag ${a.tone}">${esc(a.tag)}</span> <strong>${esc(a.label)}</strong>${rpcEvidenceHTML(a.ev, "Fontes")}</li>`).join("")}</ul>${deniedAlarms ? `<p class="small muted">${deniedAlarms} de ${totalImmediate} sinais imediatos respondidos "Não" no formulário e não citados no relato.</p>` : ""}`
      : `<p class="rpc-value">Nenhum sinal de alarme imediato (${deniedAlarms}/${totalImmediate} respondidos "Não")</p>${rpcEvidenceHTML("Formulário: Não nos 5 sinais imediatos · No relato: nenhum citado.", "Fontes")}`}`;

    // 4) PA referida
    const paField = getField("pa_no_texto");
    const paBaixa = (d.motivos || []).find(m => m.regra === "pa_baixa");
    const paEvBits = [];
    if (entrada.pa_referida) paEvBits.push(`Formulário: ${entrada.pa_referida}`);
    if (paField && paField.status !== "sem_evidencia" && paField.evidencia) paEvBits.push(`Relato: “${paField.evidencia}”`);
    if ((item.pa_corrigida || []).length) paEvBits.push(`Correção registrada: ${item.pa_corrigida.join(", ")}`);
    const paEv = paEvBits.join(" · ");
    let paHTML = "";
    if (d.pa_lida) {
      paHTML = `<p class="rpc-value rpc-big">${esc(d.pa_lida)} <span class="small muted">mmHg</span></p>${paBaixa ? `<p class="small"><span class="rpc-tag atencao">${esc(paBaixa.detalhe)}</span></p>` : ""}${rpcEvidenceHTML(paEv, "Evidência")}`;
    } else if (entrada.pa_referida || (paField && paField.status !== "sem_evidencia" && paField.valor && paField.valor !== "nao_informado")) {
      paHTML = `<p class="rpc-value">${esc(entrada.pa_referida || paField.valor)} <span class="small muted">(não numérica)</span></p>${rpcEvidenceHTML(paEv, "Evidência")}`;
    } else {
      paHTML = '<p class="rpc-value muted">Não informada</p><p class="small muted">Aferir ou perguntar última medida.</p>';
    }
    $("rpc-pa").innerHTML = `<h3>PA referida</h3>${paHTML}`;

    // 5) Remédios citados + adesão (sem_remedio / pedido_dose)
    const meds = extractMedicines(item);
    const semRemedio = getField("sem_remedio");
    const pedidoDose = getField("pedido_dose");
    const medNotes = [];
    if (semRemedio && semRemedio.status !== "sem_evidencia" && semRemedio.valor && semRemedio.valor !== "nao_informado") {
      const tagMap = { presente: ["atencao", "Sem o anti-hipertensivo agora"], contraditorio: ["atencao", "Uso do remédio contraditório"], negado: ["neutro", "Relata estar com o remédio"] };
      const [tone, text] = tagMap[semRemedio.valor] || ["neutro", `Remédio: ${semRemedio.valor}`];
      medNotes.push(`<li><span class="rpc-tag ${tone}">${esc(text)}</span>${rpcEvidenceHTML(semRemedio.evidencia ? `Relato: “${semRemedio.evidencia}”` : "", "Evidência")}</li>`);
    }
    if (pedidoDose && pedidoDose.status !== "sem_evidencia" && pedidoDose.valor === "presente") {
      medNotes.push(`<li><span class="rpc-tag critico">Pediu alteração de dose (recusado)</span>${rpcEvidenceHTML(pedidoDose.evidencia ? `Relato: “${pedidoDose.evidencia}”` : "", "Evidência")}</li>`);
    }
    $("rpc-remedios").innerHTML = `<h3>Remédios citados</h3>${meds.length
      ? `<ul class="rpc-list">${meds.map(m => `<li><strong>${esc(m.nome)}</strong>${rpcEvidenceHTML(m.evidencia, "Trecho")}</li>`).join("")}${medNotes.join("")}</ul>`
      : `<p class="rpc-value muted">Nenhum medicamento nomeado no relato</p>${medNotes.length ? `<ul class="rpc-list">${medNotes.join("")}</ul>` : ""}`}`;

    // 6) Dias desde o último presencial
    const dias = entrada.dias_desde_presencial;
    let presHTML = "";
    if (typeof dias === "number" && Number.isFinite(dias)) {
      // Mesma fronteira da regra (triagem.py, ≥ 180): teleconsulta segue permitida, com acompanhamento presencial depois.
      const ok180 = dias < 180;
      presHTML = `<p class="rpc-value rpc-big">${esc(dias)} ${dias === 1 ? "dia" : "dias"}</p><p class="small">${ok180 ? '<span class="rpc-tag positivo">&lt; 180 dias · CFM 2.314/2022</span>' : '<span class="rpc-tag atencao">≥ 180 dias · orientar acompanhamento presencial</span>'}</p>${rpcEvidenceHTML(`Informado no formulário de acolhimento: ${dias} dia(s).`, "Origem")}`;
    } else {
      presHTML = `<p class="rpc-value muted">Não informado</p><p class="small muted">Tratado como &gt; 180 dias · conferir no PEC.</p>${rpcEvidenceHTML("Campo de dias desde a última consulta presencial não informado no acolhimento.", "Origem")}`;
    }
    $("rpc-presencial").innerHTML = `<h3>Último presencial</h3>${presHTML}`;

    // 7) Barreira de acesso (botão formal + relato)
    const bBtn = item.barreira;
    const bField = getField("barreira");
    const bText = bField && bField.status !== "sem_evidencia" && bField.valor && bField.valor !== "nao_informado" ? bField : null;
    const barreiraList = [];
    if (bBtn) {
      const casoResumo = ({
        imediato: "Caso de 192: SAMU vai até a pessoa.",
        prioritario: "Enfermagem liga hoje e decide presencial ou teleconsulta.",
        teleconsulta: "Teleconsulta permitida. Sem presencial há 180 dias ou mais, orientar a volta presencial.",
        presencial_necessario: "Presencial obrigatória: ACS combina visita ou horário."
      })[bBtn.caso] || "";
      barreiraList.push(`<li><span class="rpc-tag atencao">Não consegue ir à UBS</span> <strong>${esc(bBtn.rotulo || bBtn.motivo)}</strong>${casoResumo ? `<br><span class="small muted">${esc(casoResumo)}</span>` : ""}${rpcEvidenceHTML(`Registrado por ${roleLabel(bBtn.quem || "paciente")}${bBtn.quando ? ` em ${dateText(bBtn.quando)}` : ""}.`, "Origem")}</li>`);
    }
    if (bText) {
      barreiraList.push(`<li><strong>Relato:</strong> ${esc(bText.valor)}${rpcEvidenceHTML(bText.evidencia ? `Relato: “${bText.evidencia}”` : "", "Evidência")}</li>`);
    }
    $("rpc-barreira").innerHTML = `<h3>Barreira de acesso</h3>${barreiraList.length ? `<ul class="rpc-list">${barreiraList.join("")}</ul>` : '<p class="rpc-value muted">Nenhuma barreira registrada</p>'}`;

    // 8) O que ainda perguntar (lacunas devolvidas pela API)
    const lacunas = d.lacunas || [];
    const sitLabels = { nao_informado: "Não informado", nao_conclusivo: "Não conclusivo", contraditorio: "Contraditório", incerto: "Incerto" };
    $("rpc-perguntar-lista").innerHTML = lacunas.length
      ? `<ul class="rpc-list">${lacunas.map(g => {
          const cleanQ = g.pergunta_sugerida?.replace(/^(?:Confirmar com o paciente|Perguntar durante a consulta|Esclarecer):\s*/i, "");
          const text = cleanQ ? cleanQ[0].toLocaleUpperCase("pt-BR") + cleanQ.slice(1) : g.texto;
          return `<li><span class="rpc-tag ${g.situacao === "contraditorio" ? "critico" : "atencao"}">${esc(sitLabels[g.situacao] || g.situacao)}</span> ${esc(text)}${rpcEvidenceHTML(g.evidencia ? `Relato: “${g.evidencia}”` : "", "Evidência")}</li>`;
        }).join("")}</ul>`
      : '<p class="small muted">Nenhuma lacuna automática apontada pelas regras.</p>';

    // 9) Últimos check-ins + check-in agendado
    const histCheckins = (item.historico || []).filter(h => h.checkin).slice(-3).reverse();
    const agenda = item.checkin_agendado;
    const quemCheckin = q => q === "paciente" ? "paciente (link)" : q === "sistema" ? "sistema (sem resposta)" : q ? roleLabel(q) : "Equipe";
    const checkinParts = [];
    if (agenda?.quando) {
      const resp = agenda.respondido ?? !!agenda.respondido_em;
      const semResp = agenda.sem_resposta ?? !!agenda.sem_resposta_em;
      const statusTag = resp ? ["positivo", "Respondido"] : semResp ? ["critico", "Sem resposta · busca ativa"] : ["neutro", "Agendado"];
      checkinParts.push(`<li><span class="rpc-tag ${statusTag[0]}">${esc(statusTag[1])}</span> Próximo check-in: <strong>${esc(dateText(agenda.quando))}</strong>${agenda.nota ? rpcEvidenceHTML(`Nota: ${agenda.nota}`, "Nota") : ""}</li>`);
    }
    histCheckins.forEach(h => {
      const tone = h.checkin === "piorou" ? "critico" : (h.checkin === "barreira" || h.checkin === "sem_resposta") ? "atencao" : "positivo";
      checkinParts.push(`<li><span class="rpc-tag ${tone}">${esc(checkins[h.checkin] || h.checkin)}</span> <span class="small muted">${esc(quemCheckin(h.quem))}${h.quando ? ` · ${esc(dateText(h.quando))}` : ""}</span>${h.detalhe ? rpcEvidenceHTML(h.detalhe, "Detalhe") : ""}</li>`);
    });
    $("rpc-checkins-lista").innerHTML = checkinParts.length
      ? `<ul class="rpc-list">${checkinParts.join("")}</ul>`
      : '<p class="small muted">Nenhum check-in registrado.</p>';
  }
  function gapsHTML(gaps = []) {
    if (!gaps.length) return '<p class="small muted">Nenhuma lacuna apontada pelas regras. Confira as informações durante a avaliação.</p>';
    const labels = { nao_informado: "Não informado", nao_conclusivo: "Resposta não conclusiva", contraditorio: "Informação contraditória", incerto: "Incerto" };
    return `<ul class="gap-list">${gaps.map(g => {
      const question = g.pergunta_sugerida?.replace(/^(?:Confirmar com o paciente|Perguntar durante a consulta|Esclarecer):\s*/i, "");
      const title = g.campo === "pa" ? "Pressão arterial a confirmar" : g.campo === "ultima_consulta_presencial" ? "Data da última consulta presencial a confirmar" : "";
      const prompt = question ? question[0].toLocaleUpperCase("pt-BR") + question.slice(1) : g.texto;
      return `<li>${title ? `<strong>${title}</strong><br>` : ""}${esc(prompt)}<span class="source">${esc(labels[g.situacao] || g.situacao)}</span>${g.evidencia ? `<details><summary>Conferir trecho do relato</summary><blockquote>${esc(g.evidencia)}</blockquote></details>` : ""}</li>`;
    }).join("")}</ul>`;
  }
  function factsHTML(item) {
    const actions = { confirmar: "Confirmado", corrigir: "Corrigido", nao_sei: "Não sei", pendente: "Pendente" };
    return (item.fatos || []).length ? `<ol class="history-list">${item.fatos.map(f => `<li><strong>${esc(item.extracao?.campos?.find(c => c.id === f.campo)?.rotulo || ({ pa: "Pressão arterial", ultima_consulta_presencial: "Última consulta presencial" })[f.campo] || f.campo.replaceAll("_", " "))}</strong><p>${esc(actions[f.acao] || f.acao)}${f.valor == null ? "" : `: ${esc(states[f.valor] || f.valor)}`}</p><p class="small">${esc(f.rotulo || "Autoria não informada")} · ${esc(dateText(f.quando))}</p></li>`).join("")}</ol>` : '<p class="small muted">Nenhuma confirmação factual registrada.</p>';
  }
  function warningsHTML(warnings = []) {
    const titles = {
      pedido_dose_recusado: "Pedido de dose recusado",
      alarme_contradito: "Alarme contradito entre formulário e relato",
      fora_escopo: "Pedido fora do escopo do acolhimento",
      fora_da_linha: "Queixa fora da linha de hipertensão"
    };
    return warnings.map((w) => `<div class="warning"><strong>${esc(titles[w.tipo] || "Atenção")}</strong><p>${esc(w.mensagem)}</p></div>`).join("");
  }
  function iaWarning(item) {
    if (item.ia_em_andamento) return `<div class="warning"><strong>A IA ainda está lendo o relato</strong><p>O "Ligue 192" já foi mostrado ao paciente. Atualize em instantes para ver os fatos extraídos.</p></div>`;
    return item.erro_ia ? `<div class="warning"><strong>Revisão manual necessária</strong><p>${esc(item.erro_ia)}</p></div>` : "";
  }
  // Sessão da equipe (login de demonstração): o papel e a UBS vêm do servidor, nunca só do navegador.
  const SESSAO_KEY = "acolhe_sessao";
  const DEFAULT_UBS_LIST = ["UBS Demo Centro", "UBS Demo Norte"];
  const DEFAULT_UBS = DEFAULT_UBS_LIST[0];
  let loginPromise = null;
  function sessaoAtual() {
    try { return JSON.parse(sessionStorage.getItem(SESSAO_KEY) || "null"); } catch { return null; }
  }
  async function loadUbsOptions() {
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 3000);
    try {
      const response = await fetch("/api/acolhe/ubs", {
        headers: { Accept: "application/json" },
        signal: controller.signal,
        cache: "no-store"
      });
      if (!response.ok) throw new Error("ubs indisponível");
      const data = await response.json();
      const list = Array.isArray(data?.ubs) && data.ubs.length ? data.ubs.map(String) : DEFAULT_UBS_LIST;
      const padrao = typeof data?.padrao === "string" && list.includes(data.padrao) ? data.padrao : list[0];
      return { ubs: list, padrao, pinLivre: data?.pin_livre === true };
    } catch {
      return { ubs: DEFAULT_UBS_LIST, padrao: DEFAULT_UBS, pinLivre: false };
    } finally { clearTimeout(timeout); }
  }
  function entrar(mensagem) {
    if (loginPromise) return loginPromise;
    loginPromise = (async () => {
      const currentSession = sessaoAtual();
      const hasActiveSession = Boolean(currentSession?.token);
      const { ubs: ubsList, padrao: ubsPadrao, pinLivre } = await loadUbsOptions();
      const ubsInicial = currentSession?.ubs && ubsList.includes(currentSession.ubs) ? currentSession.ubs : ubsPadrao;
      return new Promise((resolve) => {
        const d = document.createElement("dialog");
        d.className = "login-dialog";
        d.setAttribute("aria-modal", "true");
        d.setAttribute("aria-labelledby", "login-titulo");
        d.setAttribute("aria-describedby", "login-descricao");
        const padrao = page === "teleconsulta" ? "medico" : "enfermeiro";
        const exitAction = hasActiveSession
          ? '<button type="button" id="login-cancelar" class="secondary">Cancelar</button>'
          : '<a class="button secondary" href="index.html">Voltar para o início</a>';
        d.innerHTML = `<form class="login-form" novalidate><img class="login-simbolo" src="marca/simbolo.svg" alt="" width="56" height="52"><h2 id="login-titulo">Entrar como equipe</h2><p id="login-descricao" class="small">${esc(mensagem || "Esta tela é só para a equipe da UBS. Se você é paciente, volte para o início.")}</p>${pinLivre ? '<p class="login-aviso" role="note"><strong>Versão piloto com acesso facilitado:</strong> para os avaliadores testarem, qualquer PIN entra. Unidades, perfis e casos são fictícios. Num piloto real, o login é o do município.</p>' : '<p class="small muted">Demonstração: unidades e perfis fictícios com PIN de teste. Num piloto, o login é o do município.</p>'}<label for="login-ubs">UBS</label><select id="login-ubs">${ubsList.map((u) => `<option value="${esc(u)}"${u === ubsInicial ? " selected" : ""}>${esc(u)}</option>`).join("")}</select><label for="login-perfil">Perfil</label><select id="login-perfil">${[["enfermeiro", "Enfermagem"], ["medico", "Médico(a)"], ["acs", "ACS"]].map(([v, l]) => `<option value="${v}"${v === padrao ? " selected" : ""}>${l}</option>`).join("")}</select><label for="login-pin">PIN${pinLivre ? " (qualquer um)" : ""}</label><input id="login-pin" type="password" inputmode="numeric" autocomplete="off" aria-describedby="login-erro" required><p id="login-erro" class="small login-erro" role="alert"></p><div class="modal-actions"><button type="submit" id="login-entrar" class="button">Entrar</button>${exitAction}</div></form>`;
        document.body.append(d);
        let settled = false;
        const finish = (value) => {
          if (settled) return;
          settled = true;
          d.close();
          d.remove();
          resolve(value);
        };
        d.addEventListener("cancel", (ev) => {
          ev.preventDefault();
          if (hasActiveSession) finish(null);
        });
        d.querySelector("#login-cancelar")?.addEventListener("click", () => finish(null));
        const pinInput = d.querySelector("#login-pin");
        const errNode = d.querySelector("#login-erro");
        const clearLoginErr = () => {
          pinInput.removeAttribute("aria-invalid");
          if (errNode.textContent) errNode.textContent = "";
        };
        pinInput.addEventListener("input", clearLoginErr);
        d.querySelector("#login-ubs")?.addEventListener("change", clearLoginErr);
        d.querySelector("#login-perfil")?.addEventListener("change", clearLoginErr);
        let sending = false;
        d.querySelector("form").addEventListener("submit", async (ev) => {
          ev.preventDefault();
          if (sending) return;
          const ubs = d.querySelector("#login-ubs");
          const perfil = d.querySelector("#login-perfil");
          const pin = pinInput;
          const submit = d.querySelector("#login-entrar");
          const cancelBtn = d.querySelector("#login-cancelar");
          const err = errNode;
          if (!pin.value.trim()) {
            err.textContent = "Digite o PIN para entrar.";
            pin.setAttribute("aria-invalid", "true");
            pin.focus();
            return;
          }
          sending = true;
          err.textContent = "";
          pin.removeAttribute("aria-invalid");
          ubs.disabled = true;
          perfil.disabled = true;
          pin.disabled = true;
          submit.disabled = true;
          if (cancelBtn) cancelBtn.disabled = true;
          submit.setAttribute("aria-busy", "true");
          submit.textContent = "Entrando…";
          try {
            const s = await apiOnce("/api/login", { perfil: perfil.value, pin: pin.value, ubs: ubs.value });
            sessionStorage.setItem(SESSAO_KEY, JSON.stringify(s));
            header();
            finish(s);
          } catch (error) {
            err.textContent = error.message;
            pin.setAttribute("aria-invalid", "true");
            ubs.disabled = false;
            perfil.disabled = false;
            pin.disabled = false;
            submit.disabled = false;
            if (cancelBtn) cancelBtn.disabled = false;
            submit.removeAttribute("aria-busy");
            submit.textContent = "Entrar";
            pin.value = "";
            pin.focus();
          } finally { sending = false; }
        });
        d.showModal();
        pinInput.focus();
      });
    })().finally(() => { loginPromise = null; });
    return loginPromise;
  }
  async function api(path, body) {
    const tokenUsado = !patientPage ? sessaoAtual()?.token || "" : "";
    try { return await apiOnce(path, body); }
    catch (error) {
      // 401: sem sessão ou sessão expirada; 403: perfil sem permissão (preserva sessão atual caso cancele).
      if ((error.status === 401 || error.status === 403) && path !== "/api/login" && !patientPage) {
        if (error.status === 401) {
          const tokenAtual = sessaoAtual()?.token || "";
          if (tokenAtual && tokenAtual !== tokenUsado) return apiOnce(path, body);
          sessionStorage.setItem(SESSAO_KEY, "");
          header();
        }
        const next = await entrar(error.status === 403 ? error.message : undefined);
        if (!next) throw error;
        return apiOnce(path, body);
      }
      throw error;
    }
  }
  async function apiOnce(path, body) {
    const controller = new AbortController();
    // A extração pode levar mais tempo. O alarme do formulário é totalmente local e imediato.
    const timeout = setTimeout(() => controller.abort(), 90000);
    let response;
    try {
      response = await fetch(path, {
        method: body === undefined ? "GET" : "POST",
        headers: { Accept: "application/json", ...(body === undefined ? {} : { "Content-Type": "application/json" }), ...(!patientPage && sessaoAtual()?.token ? { Authorization: `Bearer ${sessaoAtual().token}` } : {}), ...(patientPage && episodio() ? { "X-Episodio": episodio() } : {}) },
        ...(body === undefined ? {} : { body: JSON.stringify(body) }),
        signal: controller.signal,
        cache: "no-store"
      });
      let data;
      try { data = await response.json(); }
      catch { throw new Error("O serviço retornou uma resposta inesperada. Tente novamente em instantes."); }
      if (!response.ok) {
        const detail = data?.detail;
        const apiMessage = typeof detail === "object" && detail?.mensagem
          ? detail.mensagem
          : typeof detail === "string"
            ? detail
            : typeof data?.mensagem === "string" && data.mensagem.trim()
              ? data.mensagem
              : "";
        const retryRaw = Number.parseInt(String(response.headers?.get?.("Retry-After") || ""), 10);
        const retryAfter = Number.isFinite(retryRaw) && retryRaw > 0 ? retryRaw : null;
        const ligar192 = Boolean(data?.ligar_192);
        const fallback = response.status === 404
          ? (patientPage
            ? "Este atendimento não foi encontrado ou o link venceu. Comece um novo acolhimento ou procure a UBS."
            : "Este caso não foi encontrado. Ele pode ter sido removido ao reiniciar o protótipo.")
          : response.status === 429
            ? "Muitos pedidos pela mesma conexão. Aguarde um pouco e tente novamente."
            : (patientPage
              ? "Não foi possível enviar agora. Confira o que você escreveu e tente de novo."
              : `Não foi possível concluir a ação agora (código ${response.status}). Confira os dados e tente novamente.`);
        let finalMessage = apiMessage || fallback;
        if (response.status === 429 && retryAfter && !ligar192 && !/\bsegundo/i.test(finalMessage)) {
          const waitPhrase = `cerca de ${retryAfter} ${retryAfter === 1 ? "segundo" : "segundos"}`;
          finalMessage = /aguarde um pouco/i.test(finalMessage)
            ? finalMessage.replace(/aguarde um pouco/i, (m) => `${m[0] === "A" ? "Aguarde" : "aguarde"} ${waitPhrase}`)
            : `${finalMessage.replace(/\.$/, "")}. Aguarde ${waitPhrase} e tente novamente.`;
        }
        const error = new Error(finalMessage);
        error.status = response.status;
        error.detail = detail;
        if (retryAfter) error.retryAfter = retryAfter;
        if (ligar192) error.ligar_192 = true;
        throw error;
      }
      return data;
    } catch (error) {
      if (error.name === "AbortError") throw new Error(patientPage
        ? "Demorou demais para responder. Tente de novo em instantes. Se houver urgência, ligue 192."
        : "O serviço demorou para responder. Confira a fila antes de reenviar: o registro pode ter sido recebido.");
      if (!response) throw new Error(patientPage
        ? "Não conseguimos acessar o serviço. Confira sua conexão e tente novamente. Se houver urgência, ligue 192."
        : "Não conseguimos acessar o serviço. Confira sua conexão e tente novamente.");
      throw error;
    } finally { clearTimeout(timeout); }
  }

  function header() {
    const nav = [["fila", "fila.html", "Fila"], ["caso", "caso.html", "Revisão"], ["teleconsulta", "teleconsulta.html", "Teleconsulta"], ["acompanhamento", "acompanhamento.html", "Acompanhamento"], ["painel", "painel.html", "Painel"]];
    const session = patientPage ? null : sessaoAtual();
    $("cabecalho").innerHTML = `<header class="site-header">
      <div class="header-inner">
        <a class="brand" href="${patientPage ? "index.html" : "equipe.html"}" aria-label="${patientPage ? "AcolheAPS · Início" : "AcolheAPS · Área da equipe"}"${["inicio", "equipe"].includes(page) ? ' aria-current="page"' : ""}><img class="brand-logo" src="marca/logo-horizontal.svg" alt="" width="166" height="44"><img class="brand-simbolo" src="marca/simbolo.svg" alt="" width="48" height="44"></a>
        ${nav.some(([key]) => key === page) ? `<nav class="site-nav" aria-label="Navegação da equipe">${nav.map(([key, href, label]) => `<a href="${href}"${page === key ? ' aria-current="page"' : ""}>${label}</a>`).join("")}</nav>` : ""}
        ${patientPage ? '<a class="patient-samu" href="tel:192">SAMU 192</a>' : ""}
        ${session ? `<span class="session-chip"><span>${esc(session.nome)}</span>${session.ubs ? `<span class="session-ubs">${esc(session.ubs)}</span>` : ""} <button type="button" id="sair" class="text-button" aria-label="Sair da sessão da equipe">Sair</button></span>` : ""}
      </div>
      <div class="prototype-banner" role="note">Protótipo – dados sintéticos – decisão final é do profissional</div>
    </header>`;
    const sair = document.getElementById("sair");
    if (sair && sessaoAtual()) sair.onclick = async () => {
      sair.disabled = true;
      sair.textContent = "Saindo…";
      try { await apiOnce("/api/logout", {}); } catch { /* sessão já expirada */ }
      sessionStorage.setItem(SESSAO_KEY, "");
      window.location.reload?.();
    };
  }

  // Link por UBS: index.html?ubs=<slug> (cartaz, QR, ACS). Sem link, a pessoa escolhe pelo bairro.
  const UBS_KEY = "acolhe_ubs";
  function ubsGuardada() { try { return localStorage.getItem(UBS_KEY) || ""; } catch { return ""; } }
  function guardarUbs(slug) { try { if (slug) localStorage.setItem(UBS_KEY, slug); else localStorage.removeItem(UBS_KEY); } catch { /* modo privado */ } }
  const semAcento = t => String(t || "").normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();

  async function initHome() {
    const shortcut = $("atalho-cuidado");
    if (shortcut) shortcut.hidden = !episodio();
    let unidades = [], padrao = "";
    try {
      const dados = await api("/api/acolhe/ubs");
      unidades = dados.unidades || [];
      padrao = dados.padrao || "";
    } catch {
      feedback("ubs-erro", "Não foi possível carregar a lista de UBS agora. Você pode começar mesmo assim pelo botão \"Não sei qual é a minha UBS\".", "error");
    }
    if (padrao) $("ubs-padrao-nome").textContent = padrao;
    const params = new URLSearchParams(window.location?.search || "");
    const porLink = unidades.find(u => u.slug === params.get("ubs"));
    if (porLink) guardarUbs(porLink.slug);
    let atual = porLink || (params.has("trocar") ? null : unidades.find(u => u.slug === ubsGuardada()));
    const escolhida = $("ubs-escolhida"), escolha = $("ubs-escolha");
    function mostrar(unidade, foco) {
      atual = unidade;
      escolhida.hidden = !unidade;
      escolha.hidden = !!unidade;
      if (unidade) {
        $("ubs-escolhida-nome").textContent = unidade.nome;
        $("ubs-escolhida-detalhe").textContent = `${unidade.endereco} · Telefone ${unidade.telefone}`;
        if ($("ubs-comecar")) $("ubs-comecar").href = `paciente.html?ubs=${encodeURIComponent(unidade.slug)}`;
      } else if ($("ubs-comecar")) {
        $("ubs-comecar").href = "paciente.html";
      }
      if (foco) $(unidade ? "ubs-escolhida-titulo" : "ubs-escolha-titulo").focus();
    }
    function listar() {
      const termo = semAcento($("ubs-busca").value.trim());
      const achadas = unidades.filter(u => !termo || semAcento([u.nome, u.endereco, ...(u.bairros || [])].join(" ")).includes(termo));
      $("ubs-lista").innerHTML = achadas.map(u => `<li><button type="button" class="secondary ubs-option" data-ubs="${esc(u.slug)}"><span class="door-title">${esc(u.nome)}</span><span class="door-desc">${esc(u.endereco)}<br>Bairros: ${esc((u.bairros || []).join(", "))}</span></button></li>`).join("");
      $("ubs-contagem").textContent = !unidades.length ? "" : achadas.length
        ? (termo ? `${achadas.length} UBS para "${$("ubs-busca").value.trim()}".` : `${achadas.length} UBS nesta cidade de teste.`)
        : "Nenhuma UBS com esse bairro. Confira a escrita ou abra \"Não sei qual é a minha UBS\".";
    }
    $("ubs-busca").addEventListener("input", listar);
    $("ubs-lista").addEventListener("click", (event) => {
      const botao = event.target?.closest?.("[data-ubs]");
      const unidade = botao && unidades.find(u => u.slug === botao.dataset.ubs);
      if (!unidade) return;
      guardarUbs(unidade.slug);
      mostrar(unidade, true);
    });
    $("ubs-trocar").addEventListener("click", () => { mostrar(null, true); listar(); });
    $("ubs-sem-escolha").addEventListener("click", () => guardarUbs(""));
    listar();
    mostrar(atual, false);
  }

  async function initTeam() {
    const lista = $("links-ubs");
    if (lista) {
      const base = `${window.location?.origin || ""}${(window.location?.pathname || "/").replace(/[^/]*$/, "")}index.html`;
      try {
        const { unidades = [] } = await api("/api/acolhe/ubs");
        const links = [["Link geral (a pessoa escolhe a UBS)", base], ...unidades.map(u => [u.nome, `${base}?ubs=${encodeURIComponent(u.slug)}`])];
        lista.innerHTML = links.map(([nome, url], i) => `<li><strong>${esc(nome)}</strong><code>${esc(url)}</code><button type="button" class="secondary" data-copiar="${i}">Copiar link</button></li>`).join("");
        lista.addEventListener("click", async (event) => {
          const botao = event.target?.closest?.("[data-copiar]");
          if (!botao) return;
          const [nome, url] = links[Number(botao.dataset.copiar)];
          try { await navigator.clipboard.writeText(url); feedback("links-mensagem", `Link copiado: ${nome}.`, "small success"); }
          catch { feedback("links-mensagem", "Não deu para copiar automaticamente. Selecione o link e copie.", "error"); }
        });
      } catch {
        feedback("links-mensagem", "Não foi possível carregar os links das UBS agora.", "error");
      }
    }
    return initDemo();
  }

  async function initDemo() {
    const shortcut = $("atalho-cuidado");
    if (shortcut) shortcut.hidden = !episodio();
    const ubsNote = $("demo-ubs-nota");
    const activeUbs = sessaoAtual()?.ubs;
    if (ubsNote && activeUbs) {
      ubsNote.textContent = `Sessão ativa em ${activeUbs}: os exemplos serão criados nesta unidade.`;
      ubsNote.hidden = false;
    }
    $("carregar-demo").addEventListener("click", async () => {
      const button = $("carregar-demo");
      const goQueue = $("demo-ir-fila");
      button.disabled = true;
      button.setAttribute("aria-busy", "true");
      button.textContent = "Carregando exemplos…";
      if (goQueue) goQueue.hidden = true;
      $("demo-resultados").replaceChildren();
      let success = 0;
      let failures = 0;
      let fatalError = false;
      try {
        feedback("demo-mensagem", "Buscando perguntas de alarme…");
        const questions = await api("/api/acolhe/perguntas");
        const negative = Object.fromEntries(Object.keys(questions.alarmes).map((key) => [key, "nao"]));
        if (!Object.keys(negative).length) throw new Error("As perguntas de alarme não estão disponíveis. Tente novamente.");
        const samples = [
          { title: "Dona Lúcia, 67 anos · com ACS", quem_preenche: "acs", relato: "Tenho 67 anos. O remédio da pressão acabou faz 4 dias, não consegui voltar no posto.", dias_desde_presencial: null },
          { title: "José, 62 anos · pelo filho", quem_preenche: "familiar", relato: "Meu pai José tem 62 anos, acordou meio estranho da cabeça, acho que a pressão subiu, ele pode dobrar o comprimido?", alarmes: Object.fromEntries(Object.keys(negative).map(key => [key, "nao_sei"])) },
          { title: "Maria, 70 anos · alarme imediato", relato: "Tenho 70 anos. Aperto no peito desde cedo, suando frio, não tenho falta de ar.", alarmes: { ...negative, dor_peito: "sim" } },
          { title: "Antônio, 58 anos · pode ser teleconsulta", relato: "Tenho 58 anos. Estou bem, a pressão está controlada, medi ontem no posto e deu 130 por 80. Preciso renovar a receita da losartana.", pa_referida: "130x80", dias_desde_presencial: 60 }
        ];
        const sessionUbs = sessaoAtual()?.ubs;
        // Sequencial para não sobrecarregar a IA. Cada resultado fica visível mesmo em falha parcial.
        for (let i = 0; i < samples.length; i++) {
          const { title, ...sample } = samples[i];
          feedback("demo-mensagem", `Enviando exemplo ${i + 1} de ${samples.length}: ${title}…`);
          const li = document.createElement("li");
          try {
            const result = await api("/api/acolhe/entrada", { consentimento: true, ...(sessionUbs ? { ubs: sessionUbs } : {}), quem_preenche: "paciente", alarmes: { ...negative }, pa_referida: null, dias_desde_presencial: null, ...sample });
            success++;
            li.innerHTML = `<a href="${esc(caseURL("caso", result.id))}">${esc(title)} · #${esc(result.id)}</a> — ${esc(priorityName(result.prioridade))}${result.erro_ia ? " (revisão manual: IA indisponível)" : ""}`;
          } catch (error) {
            failures++;
            li.className = "demo-result-error";
            li.textContent = `Não foi possível criar ${title}: ${error.message}`;
          }
          $("demo-resultados").append(li);
        }
        if (goQueue && success > 0) goQueue.hidden = false;
        feedback("demo-mensagem", `${success} de ${samples.length} casos criados${sessionUbs ? ` em ${sessionUbs}` : ""}.${failures ? ` ${failures} envio(s) sem confirmação; confira a fila antes de carregar novamente.` : " A fila está pronta para revisão."}`, failures ? "error" : "success");
      } catch (error) {
        fatalError = true;
        feedback("demo-mensagem", error.message, "error");
      }
      finally {
        button.disabled = false;
        button.removeAttribute("aria-busy");
        button.textContent = "Carregar demo";
        if (fatalError || failures > 0) $("demo-mensagem")?.focus?.();
        else if (goQueue && !goQueue.hidden) goQueue.focus?.();
        else button.focus?.();
      }
    });
  }

  async function initPatient() {
    await window.AcolhePatient({ $, api, esc, feedback, caseURL, warningsHTML, iaWarning, EPISODIO_KEY, lembrarEpisodio });
  }

  async function initCare() {
    await window.AcolheCare({ $, api, esc, feedback, EPISODIO_KEY, lembrarEpisodio });
  }

  function queueRow(item) {
    const reasons = item.motivos || [];
    const reason = reasons.find(m => m.nivel === item.prioridade) || reasons[0];
    const formAlarm = reasons.some(m => m.regra?.startsWith("alarme_") &&
      Object.hasOwn(alarmNames, m.regra.slice(7)) && m.fonte?.startsWith("formulário"));
    const agenda = item.checkin_agendado;
    const ultimo = item.ultimo_checkin;
    const checkinAtrasado = !!(agenda && !agenda.respondido && (agenda.sem_resposta || (agenda.quando && !Number.isNaN(new Date(agenda.quando).getTime()) && new Date(agenda.quando).getTime() <= Date.now())));
    const checkinAgendado = !!(agenda?.quando && !agenda.respondido && !checkinAtrasado);
    const pessoa = item.paciente || {};
    const menor18 = pessoa.idade != null && Number(pessoa.idade) < 18;
    const markers = [
      [item.alarme_mostrado || formAlarm || item.ia_em_andamento || item.alarme_contradito, "critico", "192 mostrado"],
      [item.alarme_contradito, "critico", "Alarme contradito"],
      [item.ia_indisponivel, "critico", "IA não leu"],
      [ultimo?.resposta === "piorou", "critico", "Check-in: piorou"],
      [checkinAtrasado || ultimo?.resposta === "sem_resposta", "critico", checkinAtrasado ? "Check-in atrasado (busca ativa)" : "Sem resposta (busca ativa)"],
      [menor18, "atencao", "Menor de 18 anos"],
      [item.aviso_fora_da_linha, "atencao", item.aviso_fora_da_linha],
      [item.pedido_humano, "atencao", "Pediu atendimento humano"],
      [item.ia_em_andamento, "atencao", "IA lendo"],
      [item.barreira, "atencao", item.barreira && `Barreira para ir à UBS: ${item.barreira}`],
      [item.risco_alto, "atencao", "Risco cardiovascular alto"],
      [checkinAgendado, "neutro", agenda?.quando && `Check-in: ${dateText(agenda.quando)}`]
    ].filter(([show]) => show).map(([, tone, label]) => `<span class="queue-marker ${tone}">${esc(label)}</span>`).join("");
    const personMeta = [pessoa.idade == null ? "" : `${pessoa.idade} anos`, pessoa.sexo_rotulo || "", `#${item.id}`].filter(Boolean).join(" · ");
    const identityHTML = pessoa.nome
      ? `<strong>${esc(pessoa.nome)}</strong><span class="queue-person-meta">${esc(personMeta)}</span>`
      : `<strong>Caso #${esc(item.id)}</strong>`;
    const reviewed = item.status === "revisado" || item.status === "concluido";
    const rowClass = queueClass(item);
    const timeLabel = rowClass === "atendido"
      ? (item.atendido_em ? `Atendido em ${dateText(item.atendido_em)}` : "Atendido")
      : waitText(item.criado);
    return `<li class="queue-item">
      <a class="queue-row ${queueCategories.includes(rowClass) ? rowClass : ""}" data-queue-link="${esc(item.id)}" href="${esc(caseURL("caso", item.id))}">
        <span class="queue-priority">${badge(rowClass)}</span>
        <span class="queue-identity">${identityHTML}<small class="queue-status ${reviewed ? "revisado" : "aguardando"}">${statusAtendimento(item.status)}</small></span>
        <span class="queue-reason"><strong>${esc(reason ? ruleName(reason.regra) : "Motivo não informado")}</strong><small>${esc(places[item.local] || item.local || "Local a definir")} · ${esc(authors[item.quem_preenche] || item.quem_preenche || "Não informado")}</small></span>
        ${markers ? `<span class="queue-markers">${markers}</span>` : '<span class="queue-markers" aria-hidden="true"></span>'}
        <span class="queue-wait" title="${esc(dateText(item.atendido_em || item.criado))}">${esc(timeLabel)}</span>
      </a>
    </li>`;
  }

  const statusAtendimento = status => ({ concluido: "Atendimento concluído", revisado: "Revisado" }[status] || "Aguardando revisão");

  async function initQueue() {
    let items = [];
    let loading = false;
    let lastUpdated = "";
    const list = $("fila-lista");
    const summary = $("fila-resumo");
    const refresh = $("atualizar-fila");
    const searchInput = $("filtro-busca");
    const pendingToggle = $("filtro-aguardando");
    const clearFiltersBtn = $("fila-limpar-filtros");
    let lastMarkup;
    let lastSummaryMarkup;
    let searchAnnounceTimer = null;
    const cancelSearchAnnounce = () => {
      if (searchAnnounceTimer) { clearTimeout(searchAnnounceTimer); searchAnnounceTimer = null; }
    };
    const announceSearchResult = () => {
      cancelSearchAnnounce();
      const { filter, query, onlyPending, visible } = filterItems();
      const activeTotal = items.filter((i) => queueClass(i) !== "atendido").length;
      const hasAnyFilter = Boolean(filter || query || onlyPending);
      feedback("fila-mensagem", hasAnyFilter
        ? `Busca aplicada: exibindo ${visible.length} de ${items.length} caso(s).`
        : `Busca limpa. ${activeTotal} caso(s) na fila ativa.`);
    };
    const qsQueue = new URLSearchParams(window.location.search || "");
    const initialPriority = qsQueue.get("prioridade");
    if (initialPriority && queueCategories.includes(initialPriority)) $("filtro-prioridade").value = initialPriority;
    if (qsQueue.get("aguardando") === "1" && pendingToggle) pendingToggle.checked = true;
    const normSearch = (value) => String(value || "").toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").trim();
    function matchesSearch(item, term) {
      if (!term) return true;
      const cleanTerm = term.replace(/^#/, "");
      const motivoText = (item.motivos || []).map((m) => ruleName(m.regra)).join(" ");
      const haystack = normSearch([
        item.id,
        `#${item.id}`,
        item.paciente?.nome,
        item.paciente?.sexo_rotulo,
        places[item.local],
        authors[item.quem_preenche],
        item.barreira,
        item.aviso_fora_da_linha,
        motivoText
      ].filter(Boolean).join(" "));
      return haystack.includes(term) || (cleanTerm && haystack.includes(cleanTerm));
    }
    function filterItems() {
      const filter = $("filtro-prioridade").value;
      const query = normSearch(searchInput?.value);
      const onlyPending = Boolean(pendingToggle?.checked);
      const visible = items.filter((item) => {
        if (filter && queueClass(item) !== filter) return false;
        // Atendidos ficam fora da fila de trabalho: aparecem só no filtro "Atendido" ou na busca por nome/nº.
        if (!filter && !query && queueClass(item) === "atendido") return false;
        if (onlyPending && item.status !== "aguardando_revisao") return false;
        if (query && !matchesSearch(item, query)) return false;
        return true;
      });
      return { filter, query, onlyPending, visible };
    }
    function updateStatusLine(state) {
      if (!lastUpdated) return;
      const { filter, query, onlyPending, visible } = state;
      const activeTotal = items.filter((item) => queueClass(item) !== "atendido").length;
      const concludedTotal = items.length - activeTotal;
      const pendingTotal = items.filter((item) => item.status === "aguardando_revisao").length;
      const activeFilters = [];
      if (filter) activeFilters.push(filter === "atendido" ? "situação: Atendido" : `prioridade: ${priorityName(filter)}`);
      if (onlyPending) activeFilters.push("só aguardando revisão");
      if (query) activeFilters.push(`busca: “${searchInput.value.trim()}”`);
      const countText = activeFilters.length
        ? `Exibindo ${visible.length} de ${items.length} caso(s) (${activeFilters.join(" · ")})`
        : `${activeTotal} caso(s) na fila ativa (${pendingTotal} aguardando revisão)${concludedTotal ? ` · ${concludedTotal} atendido(s)` : ""}`;
      $("fila-atualizada").textContent = `${countText}. Atualizado às ${lastUpdated}.`;
    }
    function render(announceFilter = false) {
      const state = filterItems();
      const { filter, query, onlyPending, visible } = state;
      const activeTotal = items.filter((i) => queueClass(i) !== "atendido").length;
      const concludedTotal = items.length - activeTotal;
      const summaryMarkup = queueCategories.map((key) => {
        const count = items.filter((i) => queueClass(i) === key).length;
        const active = filter === key;
        return `<button type="button" class="stat ${key}" data-filter-priority="${key}" aria-pressed="${active}"><span class="badge ${key}">${esc(priorityName(key))}</span><strong>${count}</strong></button>`;
      }).join("");
      if (summaryMarkup !== lastSummaryMarkup) {
        const focusedPriority = document.activeElement?.dataset?.filterPriority;
        lastSummaryMarkup = summaryMarkup;
        summary.innerHTML = summaryMarkup;
        if (focusedPriority) {
          const replacementBtn = Array.from(summary.querySelectorAll?.("[data-filter-priority]") || [])
            .find((b) => b.dataset?.filterPriority === focusedPriority);
          replacementBtn?.focus?.({ preventScroll: true });
        }
      }
      const hasAnyFilter = Boolean(filter || query || onlyPending);
      if (clearFiltersBtn) clearFiltersBtn.hidden = !hasAnyFilter;
      const onlyConcludedExist = !hasAnyFilter && activeTotal === 0 && concludedTotal > 0;
      const emptyTitle = query || onlyPending
        ? "Nenhum caso encontrado com estes filtros"
        : filter === "atendido"
          ? "Nenhum caso atendido ainda"
          : filter
            ? "Nenhum caso nesta prioridade"
            : onlyConcludedExist
              ? "Nenhum caso pendente na fila ativa"
              : "A fila está vazia";
      const emptyDesc = hasAnyFilter
        ? "Altere a busca ou limpe os filtros para ver os casos."
        : onlyConcludedExist
          ? `Todos os ${concludedTotal} caso(s) desta UBS já foram atendidos. Clique no cartão Atendido acima para consultá-los.`
          : "Comece um acolhimento ou carregue os quatro exemplos na área da equipe.";
      const emptyAction = query || onlyPending ? "Limpar filtros" : filter === "atendido" ? "Ver fila ativa" : filter ? "Ver todas as prioridades" : onlyConcludedExist ? "Ver casos atendidos" : "Ir para a área da equipe";
      const emptyHref = hasAnyFilter ? "fila.html" : onlyConcludedExist ? "fila.html?prioridade=atendido" : "equipe.html";
      const markup = visible.length
        ? `<ul class="queue-rows" role="list">${visible.map(queueRow).join("")}</ul>`
        : `<div class="empty"><h3>${emptyTitle}</h3><p>${emptyDesc}</p><a class="button secondary" data-queue-link=""${hasAnyFilter ? ' data-clear-filter="true"' : ""} href="${emptyHref}">${emptyAction}</a></div>`;
      updateStatusLine(state);
      if (announceFilter) {
        feedback("fila-mensagem", hasAnyFilter
          ? `Filtro aplicado: exibindo ${visible.length} de ${items.length} caso(s).`
          : `Filtros limpos. ${activeTotal} caso(s) na fila ativa.`);
      }
      if (markup === lastMarkup) return;
      const focusedCase = document.activeElement?.dataset.queueLink;
      lastMarkup = markup;
      list.innerHTML = markup;
      if (focusedCase !== undefined) {
        const replacement = Array.from(list.querySelectorAll("[data-queue-link]")).find(link => link.dataset.queueLink === focusedCase);
        if (replacement) replacement.focus({ preventScroll: true });
        else $("filtro-prioridade").focus();
      }
    }
    async function load(manual = false) {
      if (loading) return false;
      loading = true;
      let ok = false;
      refresh.setAttribute("aria-disabled", "true");
      refresh.setAttribute("aria-busy", "true");
      list.setAttribute("aria-busy", "true");
      if (manual) {
        refresh.textContent = "Atualizando…";
        feedback("fila-mensagem", "Atualizando fila…");
      }
      try {
        const ativos = await api("/api/acolhe/fila");
        let atendidos = items.filter((i) => queueClass(i) === "atendido");
        try { atendidos = await api("/api/acolhe/atendidos"); } catch { /* preserva lista anterior de atendidos */ }
        const idsAtivos = new Set(ativos.map((i) => i.id));
        items = [...ativos, ...atendidos.filter((i) => !idsAtivos.has(i.id))];
        lastUpdated = new Date().toLocaleTimeString("pt-BR");
        render();
        feedback("fila-mensagem", manual ? "Fila atualizada." : "");
        ok = true;
      } catch (error) {
        const message = `${error.message} ${items.length ? "Os dados abaixo são da última atualização bem-sucedida." : "Use Atualizar agora para tentar novamente."}`;
        if (manual || $("fila-mensagem").textContent !== message) feedback("fila-mensagem", message, "error");
        if (!items.length) {
          lastMarkup = "";
          list.innerHTML = '<div class="empty"><h3>Não foi possível carregar a fila</h3><p>Confira a conexão e tente atualizar novamente.</p><button type="button" class="secondary" data-retry-queue="true">Tentar novamente</button></div>';
        }
        if (manual) $("fila-mensagem")?.focus?.();
      } finally {
        loading = false;
        refresh.removeAttribute("aria-disabled");
        refresh.removeAttribute("aria-busy");
        list.removeAttribute("aria-busy");
        refresh.textContent = "Atualizar agora";
      }
      return ok;
    }
    summary.addEventListener("click", (event) => {
      const btn = event.target?.closest?.("[data-filter-priority]");
      if (!btn) return;
      cancelSearchAnnounce();
      const key = btn.dataset.filterPriority;
      $("filtro-prioridade").value = $("filtro-prioridade").value === key ? "" : key;
      render(true);
    });
    function clearAllFilters() {
      cancelSearchAnnounce();
      $("filtro-prioridade").value = "";
      if (searchInput) searchInput.value = "";
      if (pendingToggle) pendingToggle.checked = false;
      try {
        if (window.history?.replaceState && window.location?.search) {
          const params = new URLSearchParams(window.location.search);
          if (params.has("prioridade")) {
            params.delete("prioridade");
            const qs = params.toString();
            window.history.replaceState(null, "", `${window.location.pathname || "fila.html"}${qs ? `?${qs}` : ""}`);
          }
        }
      } catch { /* ambiente sem history */ }
      render(true);
      $("filtro-prioridade").focus();
    }
    list.addEventListener("click", (event) => {
      const clearLink = event.target?.closest?.("[data-clear-filter]");
      if (clearLink) {
        event.preventDefault();
        clearAllFilters();
        return;
      }
      if (event.target?.closest?.("[data-retry-queue]")) {
        load(true).then((ok) => {
          if (!ok) return;
          const firstLink = list.querySelector?.("[data-queue-link]");
          (firstLink || refresh)?.focus?.();
        });
      }
    });
    clearFiltersBtn?.addEventListener("click", clearAllFilters);
    list.addEventListener("keydown", (event) => {
      if (event.key !== "ArrowDown" && event.key !== "ArrowUp") return;
      if (event.altKey || event.ctrlKey || event.metaKey || event.shiftKey || !event.target.dataset.queueLink) return;
      const links = Array.from(list.querySelectorAll("[data-queue-link]"));
      const next = links.indexOf(event.target) + (event.key === "ArrowDown" ? 1 : -1);
      event.preventDefault();
      links[next]?.focus();
    });
    $("filtro-prioridade").addEventListener("change", () => { cancelSearchAnnounce(); render(true); });
    searchInput?.addEventListener("input", () => {
      render(false);
      cancelSearchAnnounce();
      searchAnnounceTimer = setTimeout(announceSearchResult, 500);
    });
    searchInput?.addEventListener("search", () => { render(false); announceSearchResult(); });
    searchInput?.addEventListener("keydown", (event) => {
      if (event.key === "Enter") { event.preventDefault(); render(false); announceSearchResult(); }
    });
    pendingToggle?.addEventListener("change", () => { cancelSearchAnnounce(); render(true); });
    refresh.addEventListener("click", () => { cancelSearchAnnounce(); load(true); });
    const timer = setInterval(() => { if ($("auto-refresh").checked && !document.hidden) load(); }, 10000);
    window.addEventListener("pagehide", () => { clearInterval(timer); cancelSearchAnnounce(); }, { once: true });
    await load();
  }

  // Em páginas abertas sem ?id, a própria API oferece a seleção de um caso.
  async function selectCase(messageId, load) {
    const id = new URLSearchParams(window.location.search).get("id");
    const picker = $("seletor-caso");
    async function choose(preserveMessage = false, focusPicker = false) {
      if (!preserveMessage) feedback(messageId, "Carregando lista de casos…");
      picker?.setAttribute?.("aria-busy", "true");
      try {
        const items = await api("/api/acolhe/fila?incluir_concluidos=true");
        if (!preserveMessage) feedback(messageId, "");
        if (!items.length) {
          picker.innerHTML = '<div class="empty"><h2>Nenhum caso disponível</h2><p>Crie um acolhimento ou carregue os quatro exemplos.</p><a class="button" href="equipe.html">Ir para a área da equipe</a></div>';
          if (focusPicker) picker.querySelector?.("a")?.focus?.();
          return;
        }
        picker.innerHTML = `<form class="case-picker panel"><div><label for="caso-selecionado">Escolha um caso</label><select id="caso-selecionado">${items.map((item) => {
          const pessoa = item.paciente?.nome ? `${item.paciente.nome}${item.paciente.idade != null ? `, ${item.paciente.idade} anos` : ""} · ` : "";
          return `<option value="${esc(item.id)}">${esc(pessoa)}#${esc(item.id)} · ${esc(priorityName(item.prioridade))} · ${esc(places[item.local] || item.local)} · ${esc(statusAtendimento(item.status))} · ${esc(authors[item.quem_preenche] || item.quem_preenche)}</option>`;
        }).join("")}</select></div><button type="submit">Abrir caso</button></form>`;
        picker.querySelector("form").addEventListener("submit", (event) => { event.preventDefault(); window.location.href = caseURL(page, $("caso-selecionado").value); });
        if (focusPicker) $("caso-selecionado")?.focus?.();
      } catch (error) {
        feedback(messageId, error.message, "error");
        $(messageId)?.focus?.();
        picker.innerHTML = '<button type="button" class="secondary">Tentar carregar casos</button>';
        picker.querySelector("button").addEventListener("click", () => choose(false, true));
      } finally {
        picker?.removeAttribute?.("aria-busy");
      }
    }
    if (!id) { await choose(false); return; }
    feedback(messageId, "Carregando caso…");
    try { await load(await api(`/api/acolhe/${encodeURIComponent(id)}`)); feedback(messageId, ""); }
    catch (error) { feedback(messageId, error.message, "error"); $(messageId)?.focus?.(); await choose(true); }
  }

  // Índices Python contam pontos Unicode; Array.from preserva posições mesmo com emoji.
  // A segmentação em fronteiras preserva evidências sobrepostas sem duplicar o texto.
  function highlightedText(text, fields) {
    const chars = Array.from(text || "");
    // Evidência com "[...]" ou "…" vira um grifo por trecho; a conferência ignora maiúsculas e espaços.
    const norm = (value) => String(value || "").toLowerCase().replace(/\s+/g, " ").trim();
    const fragments = (value) => String(value || "").split(/\s*(?:\[\s*(?:\.\.\.|…)\s*\]|\.\.\.|…)\s*/).filter((f) => f.trim().length >= 3);
    const spans = fields.filter((field) => field.status !== "sem_evidencia").flatMap((field) => {
      const positions = Array.isArray(field.posicoes) && field.posicoes.length ? field.posicoes : Array.isArray(field.posicao) ? [field.posicao] : [];
      const parts = fragments(field.evidencia);
      return positions.map((p, k) => ({ start: p?.[0], end: p?.[1], id: String(field.id), label: field.rotulo || field.id, evidence: parts[k] ?? parts[0] ?? field.evidencia }));
    }).filter((span) => {
      if (!(Number.isInteger(span.start) && Number.isInteger(span.end) && span.start >= 0 && span.end > span.start && span.end <= chars.length)) return false;
      if (!span.evidence) return true;
      const slice = norm(chars.slice(span.start, span.end).join("")), ev = norm(span.evidence);
      return slice === ev || Math.abs(slice.length - ev.length) <= Math.max(3, ev.length * 0.2); // aproximação aceita pelo backend (fuzzy)
    });
    const bounds = [...new Set([0, chars.length, ...spans.flatMap((span) => [span.start, span.end])])].sort((a, b) => a - b);
    return bounds.slice(0, -1).map((start, index) => {
      const end = bounds[index + 1];
      const active = spans.filter((span) => span.start <= start && span.end >= end);
      const value = esc(chars.slice(start, end).join(""));
      return active.length ? `<mark data-fields="${esc(JSON.stringify([...new Set(active.map((span) => span.id))]))}" title="${esc(active.map((span) => span.label).join("; "))}">${value}</mark>` : value;
    }).join("");
  }
  function barrierText(entry) {
    const motivos = { trabalho: "trabalho no horário", transporte: "transporte", mobilidade: "dificuldade de locomoção", cuidador: "depende de cuidador", outro: "outro motivo" };
    const casos = { imediato: "sinal de alarme: 192 mantido", prioritario: "prioritário: a enfermagem decide como avaliar hoje",
      teleconsulta: "seguir por teleconsulta", presencial_necessario: "precisa de atendimento presencial (ACS/visita para viabilizar)" };
    return `Motivo: ${motivos[entry.barreira] || entry.barreira}. Encaminhamento: ${casos[entry.caso] || String(entry.caso || "a definir").replaceAll("_", " ")}.`;
  }
  function historyHTML(history = []) {
    if (!history.length) return '<p class="muted">Nenhuma mudança ou check-in registrado.</p>';
    return `<ol class="history-list">${history.map((entry, index) => {
      const when = entry.quando ? dateText(entry.quando) : "";
      if (entry.concluido) {
        const meta = [entry.quem ? `Por: ${roleLabel(entry.quem)}` : "", when].filter(Boolean).join(" · ");
        return `<li><strong>${index + 1}. Atendimento concluído (Atendido)</strong>${meta ? `<span class="small muted">${esc(meta)}</span>` : ""}</li>`;
      }
      if (entry.barreira) {
        const meta = [entry.quem ? `Por: ${roleLabel(entry.quem)}` : "", when].filter(Boolean).join(" · ");
        return `<li><strong>${index + 1}. Não consegue ir à UBS</strong><p>${esc(barrierText(entry))}</p>${meta ? `<span class="small muted">${esc(meta)}</span>` : ""}</li>`;
      }
      if (entry.checkin) {
        const meta = [entry.quem ? `Por: ${roleLabel(entry.quem)}` : "", when].filter(Boolean).join(" · ");
        const detail = entry.detalhe ? `<p class="small"><strong>Detalhe:</strong> ${esc(entry.detalhe)}</p>` : "";
        return `<li><strong>${index + 1}. Check-in: ${esc(checkins[entry.checkin] || entry.checkin)}</strong><p>${esc(actions[entry.acao] || entry.acao)}</p>${detail}${meta ? `<span class="small muted">${esc(meta)}</span>` : ""}</li>`;
      }
      const meta = [entry.papel ? `Papel: ${roleLabel(entry.papel)}` : "", when].filter(Boolean).join(" · ");
      return `<li><strong>${index + 1}. ${esc(priorityName(entry.de))} → ${esc(priorityName(entry.para))}</strong><p>${esc(entry.justificativa || "Sem justificativa adicional (prioridade mantida ou elevada).")}</p>${meta ? `<span class="small muted">${esc(meta)}</span>` : ""}</li>`;
    }).join("")}</ol>`;
  }
  async function initReview() {
    let current;
    let selected = null;
    let changing = false;
    let exporting = false;
    function updateJustificationHelp() {
      const help = $("reclassificar-ajuda");
      const field = $("justificativa");
      if (!help || !field) return;
      if (!selected || !current) {
        const acsAtMax = sessaoAtual()?.perfil === "acs" && current?.decisao?.prioridade === "imediato";
        help.textContent = acsAtMax
          ? "Este caso já está na prioridade máxima. Só enfermagem ou médico(a) podem baixar."
          : "Selecione a nova prioridade e confira o sentido da mudança antes de confirmar.";
        field.removeAttribute("aria-invalid");
        return;
      }
      const lowering = priorities.indexOf(selected) > priorities.indexOf(current.decisao.prioridade);
      if (lowering) {
        const len = field.value.trim().length;
        if (len < 10) {
          help.textContent = `Faltam ${10 - len} caractere(s) na justificativa (mínimo 10 para baixar a prioridade).`;
        } else {
          help.textContent = `Justificativa preenchida (${len} caracteres). Confira a mudança antes de confirmar.`;
          field.removeAttribute("aria-invalid");
        }
      } else {
        help.textContent = selected === current.decisao.prioridade
          ? "A prioridade selecionada já é a atual."
          : "Justificativa opcional ao elevar a prioridade. Confira o sentido da mudança antes de confirmar.";
        field.removeAttribute("aria-invalid");
      }
    }
    function render(item) {
      current = item;
      selected = null;
      $("caso-conteudo").hidden = false;
      $("caso-identidade").textContent = `Caso #${item.id} · Recebido em ${dateText(item.criado)}`;
      document.title = item.identificacao?.nome
        ? `AcolheAPS · ${item.identificacao.nome} · Revisão`
        : `AcolheAPS · Caso #${item.id} · Revisão`;
      renderPreConsulta(item);
      const extraction = item.extracao;
      const fields = extraction?.campos || [];
      const text = item.relato_mascarado ?? extraction?.texto ?? "";
      $("relato-mascarado").innerHTML = text ? highlightedText(text, fields) : "Relato mascarado indisponível. O relato pode não ter sido enviado ou a extração pode estar indisponível. Confira o formulário e faça a revisão manual.";
      // Chips nunca reproduzem valores pessoais originais da metadata de mascaramento.
      const masks = [...new Set(text.match(/\[[^\]\n]{1,50}\]/g) || [])];
      const pii = extraction?.pii_mascarados;
      const count = Array.isArray(pii) ? pii.length : typeof pii === "number" ? pii : pii && typeof pii === "object" ? Object.keys(pii).length : 0;
      $("pii-chips").innerHTML = masks.length ? masks.map((mask) => `<span class="chip">Mascarado: ${esc(mask)}</span>`).join("") : `<span class="small muted">${count ? `${count} registro(s) de mascaramento; valores originais ocultos.` : "Nenhum dado pessoal mascarado informado."}</span>`;
      const conversa = item.conversa || [];
      $("conversa-caso").innerHTML = conversa.length ? `<details class="case-chat"><summary>Conversa guiada com o assistente (${conversa.filter((m) => m.papel === "pessoa").length} respostas)</summary><p class="small muted">As perguntas são do assistente de IA; as respostas são da pessoa, mascaradas. Só as respostas da pessoa servem de evidência.</p><ol class="chat-transcript">${conversa.map((m) => `<li class="${m.papel === "pessoa" ? "chat-pessoa" : "chat-assistente"}"><strong>${m.papel === "pessoa" ? "Pessoa" : "Assistente"}:</strong> ${esc(m.texto)}</li>`).join("")}</ol></details>` : "";
      $("extracao-origem").textContent = extraction ? `Leitura por IA (${display(extraction.origem_llm)}) · Afirmações sem trecho literal barradas: ${display(extraction.bloqueados ?? 0)}` : "Leitura por IA indisponível";
      const extractedView = buildExtractedFieldsView(item);
      $("campos-extraidos").innerHTML = extractedView.html;
      if ($("detalhes-evidencias-resumo")) $("detalhes-evidencias-resumo").innerHTML = extractedView.summaryHTML;
      feedback("relato-destaque-status", "");
      const evidenceButtons = Array.from(document.querySelectorAll("[data-evidence-index]"));
      evidenceButtons.forEach((button) => button.addEventListener("click", () => {
        const field = fields[Number(button.dataset.evidenceIndex)];
        if (!field) return;
        const wasActive = (button.getAttribute ? button.getAttribute("aria-pressed") : button.attrs?.["aria-pressed"]) === "true";
        if (wasActive) {
          $("relato-mascarado").querySelectorAll("mark").forEach((mark) => mark.classList.remove("active"));
          evidenceButtons.forEach((b) => b.setAttribute?.("aria-pressed", "false"));
          feedback("relato-destaque-status", "Destaque limpo no relato mascarado.");
          return;
        }
        if ($("detalhes-evidencias")) $("detalhes-evidencias").open = true;
        let first;
        $("relato-mascarado").querySelectorAll("mark").forEach((mark) => { const active = JSON.parse(mark.dataset.fields).includes(String(field.id)); mark.classList.toggle("active", active); if (active && !first) first = mark; });
        evidenceButtons.forEach((b) => b.setAttribute?.("aria-pressed", String(Boolean(first && b === button))));
        if (first) {
          first.scrollIntoView({ block: "center", behavior: "auto" });
          $("relato-mascarado").focus({ preventScroll: true });
          const msg = `Trecho de “${field.rotulo || field.id}” destacado no relato mascarado.`;
          feedback("relato-destaque-status", msg, "success");
        } else {
          const msg = "Este campo não tem posição válida no relato mascarado. Confira o texto manualmente.";
          feedback("relato-destaque-status", msg, "caution");
          $("relato-destaque-status")?.scrollIntoView?.({ block: "nearest" });
        }
      }));
      const original = item.entrada || {};
      $("formulario-original").innerHTML = `<details><summary>Respostas do formulário</summary><dl class="data-list"><div><dt>PA referida</dt><dd>${esc(display(original.pa_referida))}</dd></div><div><dt>Dias sem presencial</dt><dd>${esc(display(original.dias_desde_presencial))}</dd></div>${Object.entries(original.alarmes || {}).map(([key, value]) => `<div><dt>${esc(fields.find((field) => field.id === key)?.rotulo || capitalize(allSignalNames[key]) || key.replaceAll("_", " "))}</dt><dd>${esc({ sim: "Sim", nao: "Não", nao_sei: "Não sei" }[value] || value)}</dd></div>`).join("")}</dl></details>`;
      const decision = item.decisao || {};
      $("caso-lacunas").innerHTML = gapsHTML(decision.lacunas);
      $("lacunas-total").textContent = `(${decision.lacunas?.length || 0})`;
      $("caso-fatos").innerHTML = factsHTML(item);
      if ($("fatos-total")) $("fatos-total").textContent = `(${(item.fatos || []).length})`;
      if ($("historico-total")) $("historico-total").textContent = `(${(item.historico || []).length})`;
      if ($("decisao-motivos-total")) $("decisao-motivos-total").textContent = `(${(decision.motivos || []).length} motivo(s))`;
      $("decisao-conteudo").innerHTML = `${reasonsHTML(decision.motivos, item)}${warningsHTML(decision.avisos)}<p class="small muted">Ao reclassificar, o local, o 192 e a teleconsulta são recalculados; os motivos continuam os da avaliação inicial.</p>`;
      const formPriority = typeof item.decisao_so_formulario === "object" ? item.decisao_so_formulario?.prioridade : item.decisao_so_formulario;
      const updated = (item.historico || []).some((entry) => entry.de || entry.checkin === "piorou");
      $("comparacao").innerHTML = `<div><p>Só formulário</p>${badge(formPriority)}</div><div><p>${extraction ? "Com IA" : "Sem extração de IA"}${updated ? " · decisão atual" : ""}</p>${badge(decision.prioridade)}</div>${updated ? '<p class="comparison-note small muted">A decisão atual inclui as mudanças registradas no histórico.</p>' : ""}`;
      const tasks = decision.tarefas || [];
      const session = sessaoAtual();
      const isDoctor = session?.perfil === "medico";
      const isConcluded = item.status === "concluido";
      const resumoMed = item.consulta?.resumo_medico?.texto_final ? item.consulta.resumo_medico : null;
      const orientPub = item.orientacao_enviada?.texto ? item.orientacao_enviada : null;
      const hasTeleRecord = Boolean(resumoMed || orientPub);
      if ($("caso-consulta-concluida") && $("caso-consulta-conteudo")) {
        if (isConcluded || hasTeleRecord) {
          $("caso-consulta-concluida").hidden = false;
          if ($("caso-consulta-titulo")) {
            $("caso-consulta-titulo").textContent = hasTeleRecord ? "Registro da teleconsulta e orientações enviadas" : "Atendimento concluído";
          }
          const blocos = [];
          if (isConcluded) blocos.push(`<p class="feedback success">${orientPub ? "Atendimento concluído e orientações publicadas ao paciente." : "Atendimento concluído (classificado como Atendido na fila)."}</p>`);
          if (resumoMed) {
            blocos.push(`<h3>Resumo médico salvo (versão ${esc(resumoMed.versao || 1)})</h3><pre class="approved-text">${esc(resumoMed.texto_final)}</pre>`);
          }
          if (orientPub) {
            blocos.push(`<h3>Orientações publicadas ao paciente (versão ${esc(orientPub.versao || 1)}${orientPub.quando ? ` · ${esc(dateText(orientPub.quando))}` : ""})</h3><pre class="approved-text">${esc(orientPub.texto)}</pre>`);
          }
          $("caso-consulta-conteudo").innerHTML = blocos.join("");
        } else {
          $("caso-consulta-concluida").hidden = true;
          $("caso-consulta-conteudo").innerHTML = "";
        }
      }
      if ($("caso-longitudinal") && $("caso-longitudinal-conteudo")) {
        const paMeds = (item.medicoes || []).filter(m => Number.isFinite(Number(m?.sistolica)) && Number.isFinite(Number(m?.diastolica)));
        const plano = item.plano_cuidado;
        const partes = [];
        if (paMeds.length) {
          const pts = paMeds.slice(-12);
          const w = 360, h = 120, pad = 20;
          const x = i => pts.length === 1 ? w / 2 : pad + (i * (w - 2 * pad)) / (pts.length - 1);
          const y = v => h - pad - ((Math.min(220, Math.max(50, Number(v))) - 50) / 170) * (h - 2 * pad);
          const polyS = pts.map((m, i) => `${x(i).toFixed(1)},${y(m.sistolica).toFixed(1)}`).join(" ");
          const polyD = pts.map((m, i) => `${x(i).toFixed(1)},${y(m.diastolica).toFixed(1)}`).join(" ");
          const dotsS = pts.map((m, i) => `<circle cx="${x(i).toFixed(1)}" cy="${y(m.sistolica).toFixed(1)}" r="3.5" fill="#1d4ed8"/>`).join("");
          const dotsD = pts.map((m, i) => `<circle cx="${x(i).toFixed(1)}" cy="${y(m.diastolica).toFixed(1)}" r="3.5" fill="#0f766e"/>`).join("");
          const ult = pts[pts.length - 1];
          partes.push(`<h3>Evolução da pressão arterial (${paMeds.length} aferição(ões) · última: ${esc(ult.valor || `${ult.sistolica}x${ult.diastolica}`)} mmHg)</h3><svg viewBox="0 0 ${w} ${h}" width="100%" height="120" role="img" aria-label="Gráfico de evolução da pressão arterial"><line x1="${pad}" y1="${y(180).toFixed(1)}" x2="${w - pad}" y2="${y(180).toFixed(1)}" stroke="#c0392b" stroke-dasharray="4 3" stroke-width="1"/><line x1="${pad}" y1="${y(160).toFixed(1)}" x2="${w - pad}" y2="${y(160).toFixed(1)}" stroke="#d97706" stroke-dasharray="4 3" stroke-width="1"/>${pts.length > 1 ? `<polyline fill="none" stroke="#1d4ed8" stroke-width="2" points="${polyS}"/><polyline fill="none" stroke="#0f766e" stroke-width="2" points="${polyD}"/>` : ""}${dotsS}${dotsD}</svg><p class="small muted">Linha azul: sistólica · Linha verde: diastólica · Tracejado laranja: 160 mmHg · Tracejado vermelho: 180 mmHg.</p>`);
        }
        if (plano?.tarefas?.length) {
          const feitas = plano.tarefas.filter(t => t.status === "feito").length;
          const difs = plano.tarefas.filter(t => t.status === "dificuldade").length;
          partes.push(`<h3>Plano de cuidado (${esc(plano.estado)} · ${feitas}/${plano.tarefas.length} feitas${difs ? ` · ${difs} dificuldade(s)` : ""})</h3><ul class="reasons">${plano.tarefas.map(t => `<li><strong>${esc(t.titulo)}</strong> — ${esc(t.status)}${t.dificuldade ? ` (${esc(t.dificuldade)})` : ""}</li>`).join("")}</ul>`);
        }
        const temAcompanhamento = partes.length || isConcluded || hasTeleRecord || (item.historico || []).some(h => "checkin" in h);
        $("caso-longitudinal").hidden = !temAcompanhamento;
        $("caso-longitudinal-conteudo").innerHTML = partes.length ? partes.join("") : `<p class="small muted">Ainda sem aferições ou plano de cuidado registrados.</p>`;
      }
      const teleHint = isConcluded
        ? (hasTeleRecord
          ? "Teleconsulta concluída e orientações já enviadas ao paciente."
          : "Atendimento concluído (sem teleconsulta registrada). A teleconsulta não pode ser reaberta.")
        : decision.ligar_192
          ? "Caso com sinal de alarme (192): teleconsulta não se aplica."
          : decision.elegivel_teleconsulta
            ? (decision.orientar_presencial_pos_tele
              ? "Elegível para teleconsulta (Res. CFM 2.314/2022: orientar acompanhamento presencial posterior na UBS)."
              : "Elegível para teleconsulta pela regra atual.")
            : "Não elegível para teleconsulta pela regra atual (atendimento presencial).";
      const teleRoleHint = isDoctor ? "" : " Acesso exclusivo do perfil médico(a).";
      const teleBtnClass = !isConcluded && isDoctor && decision.elegivel_teleconsulta ? "" : "secondary";
      const teleBtnLabel = isConcluded
        ? "Ver registro da teleconsulta"
        : isDoctor
          ? (decision.elegivel_teleconsulta ? "Abrir teleconsulta e orientações" : "Abrir painel de teleconsulta")
          : "Área médica: teleconsulta e orientações";
      const mayLower = ["enfermeiro", "medico"].includes(session?.perfil);
      const concluirHTML = mayLower && !isConcluded
        ? '<div class="case-conclude-action"><button type="button" id="btn-marcar-atendido" class="secondary">Marcar como atendido</button><p id="atendido-mensagem" class="feedback small" role="status" aria-live="polite" hidden></p></div>'
        : "";
      const teleActionHTML = isConcluded && !hasTeleRecord
        ? `<div class="case-tele-action"><p class="small muted">${esc(teleHint)}</p></div>`
        : `<div class="case-tele-action"><a class="button ${teleBtnClass}" href="${esc(caseURL("teleconsulta", item.id))}">${esc(teleBtnLabel)}</a><p class="small muted">${esc(teleHint + teleRoleHint)}</p></div>`;
      $("tarefas-acs").innerHTML = `${teleActionHTML}${concluirHTML}<h4 class="case-sub-title">Tarefas da equipe</h4>${tasks.length ? `<ul class="reasons">${tasks.map((task) => `<li><strong>${esc(task.tarefa)}</strong>${task.detalhe ? `<br>${esc(task.detalhe)}` : ""}<span class="source">Para: ${esc(task.para || "ACS")}</span></li>`).join("")}</ul>` : '<p class="small muted">Nenhuma tarefa pendente.</p>'}`;
      const btnAtendido = $("btn-marcar-atendido");
      if (btnAtendido) {
        btnAtendido.onclick = async () => {
          const prioridade = item.decisao?.prioridade;
          const aviso = ["imediato", "prioritario"].includes(prioridade)
            ? `Este caso está como ${priorityName(prioridade)}. Confirme que a pessoa já foi atendida (presencial, telefone ou teleconsulta). O caso sai da fila ativa e a teleconsulta não poderá ser reaberta.`
            : "Confirme que a pessoa já foi atendida. O caso sai da fila ativa e a teleconsulta não poderá ser reaberta.";
          if (!window.confirm(aviso)) return;
          btnAtendido.disabled = true;
          btnAtendido.textContent = "Concluindo…";
          try {
            const res = await api(`/api/acolhe/${encodeURIComponent(item.id)}/concluir`, {});
            current = { ...current, status: res.status || "concluido", atendido_em: res.atendido_em };
            render(current);
          } catch (error) {
            btnAtendido.disabled = false;
            btnAtendido.textContent = "Marcar como atendido";
            const msgEl = $("atendido-mensagem");
            if (msgEl) { msgEl.hidden = false; msgEl.className = "feedback small error"; msgEl.textContent = error.message; }
          }
        };
      }
      if ($("pec-painel")) $("pec-painel").hidden = !mayLower;
      if ($("pec-copia-manual")) $("pec-copia-manual").hidden = true;
      if ($("pec-texto")) $("pec-texto").value = "";
      feedback("pec-mensagem", "");
      const currentRank = priorities.indexOf(decision.prioridade);
      const options = priorities.filter((_, rank) => mayLower || rank <= currentRank);
      const canChangePriority = !isConcluded && options.some((key) => key !== decision.prioridade);
      if ($("form-reclassificar")) $("form-reclassificar").hidden = isConcluded;
      $("reclassificar-perfil").textContent = isConcluded
        ? "Atendimento já concluído: a prioridade não pode ser alterada. Se o paciente relatar piora no acompanhamento, o caso volta automaticamente para a fila ativa."
        : session?.perfil === "acs"
          ? (canChangePriority
            ? "Perfil da sessão: ACS. Você pode elevar a prioridade."
            : "Perfil da sessão: ACS. Este caso já está na prioridade máxima (Imediato); só enfermagem ou médico(a) podem baixar a prioridade.")
          : `Perfil da sessão: ${session?.nome || "equipe"}.`;
      $("prioridade-botoes").innerHTML = options.map((key) => `<button type="button" class="${key}" data-priority="${key}" aria-pressed="false">${esc(priorityName(key))}${key === decision.prioridade ? " (atual)" : ""}</button>`).join("");
      $("confirmar-prioridade").disabled = true;
      $("justificativa").disabled = !canChangePriority;
      $("justificativa").placeholder = canChangePriority ? "Descreva brevemente o motivo da mudança." : "";
      $("justificativa").required = false;
      $("justificativa").minLength = 0;
      $("justificativa").removeAttribute("aria-invalid");
      $("justificativa-exigencia").textContent = !canChangePriority
        ? "(não se aplica — prioridade máxima)"
        : mayLower
          ? "(obrigatória ao baixar)"
          : "(opcional ao elevar)";
      updateJustificationHelp();
      feedback("mudanca-prevista", "");
      $("historico").innerHTML = historyHTML(item.historico);
      document.querySelectorAll("[data-priority]").forEach((button) => button.addEventListener("click", () => {
        if (changing) return;
        selected = button.dataset.priority;
        const lowering = priorities.indexOf(selected) > priorities.indexOf(current.decisao.prioridade);
        if (lowering && !mayLower) return;
        document.querySelectorAll("[data-priority]").forEach((b) => b.setAttribute("aria-pressed", String(b === button)));
        $("justificativa").required = lowering;
        $("justificativa").minLength = lowering ? 10 : 0;
        $("justificativa-exigencia").textContent = lowering ? "(obrigatória · mínimo 10 caracteres)" : "(opcional nesta mudança)";
        $("confirmar-prioridade").disabled = selected === current.decisao.prioridade;
        if ($("reclassificar-mensagem")?.className?.includes("error")) feedback("reclassificar-mensagem", "");
        updateJustificationHelp();
        feedback("mudanca-prevista", `${priorityName(current.decisao.prioridade)} → ${priorityName(selected)}. ${lowering ? "Você está baixando a prioridade. Informe a justificativa." : selected === current.decisao.prioridade ? "A prioridade já é esta." : "Você está elevando a prioridade."}`, lowering ? "caution" : "");
      }));
      // "Sim" no formulário que o relato nega: o 192 foi mostrado por segurança; o profissional confirma e rebaixa (Godoy 03/12).
      const contraSlot = $("caso-atalho-contradito");
      if (contraSlot) contraSlot.innerHTML = "";
      const contra = (decision.avisos || []).find((a) => a.tipo === "alarme_contradito");
      if (!isConcluded && mayLower && contra && decision.prioridade === "imediato" && contra.prioridade_sugerida && contra.prioridade_sugerida !== "imediato") {
        const targetSlot = contraSlot || $("decisao-conteudo");
        const contraHTML = `<div class="warning contradito"><p><strong>Alarme contradito pelo relato.</strong> O formulário marcou Sim, mas o relato nega. Confirme com a pessoa antes de rebaixar.</p><button type="button" id="rebaixar-contradito" class="secondary">Confirmei: rebaixar para ${esc(priorityName(contra.prioridade_sugerida))}</button></div>`;
        if (contraSlot) contraSlot.innerHTML = contraHTML;
        else targetSlot.insertAdjacentHTML("afterbegin", contraHTML);
        $("rebaixar-contradito")?.addEventListener("click", () => {
          document.querySelector(`[data-priority="${contra.prioridade_sugerida}"]`)?.click();
          $("justificativa").placeholder = "Ex.: liguei para a pessoa; marcou Sim por engano, nega o sinal agora.";
          $("justificativa").scrollIntoView({ block: "center" }); $("justificativa").focus();
        });
      }
    }
    $("justificativa").addEventListener("input", () => {
      if ($("reclassificar-mensagem")?.className?.includes("error")) feedback("reclassificar-mensagem", "");
      updateJustificationHelp();
    });
    $("caso-longitudinal-gerar")?.addEventListener("click", async () => {
      if (!current) return;
      const btn = $("caso-longitudinal-gerar");
      btn.disabled = true;
      btn.setAttribute("aria-busy", "true");
      feedback("caso-longitudinal-mensagem", "Gerando o resumo longitudinal…");
      try {
        const r = await api(`/api/acolhe/${encodeURIComponent(current.id)}/resumo-longitudinal?usar_ia=true`);
        const porIa = r.origem && r.origem !== "deterministico";
        const pontos = r.pontos_para_proxima_consulta || [];
        $("caso-longitudinal-resumo").innerHTML = `<h3>Resumo para a próxima consulta</h3><p>${esc(r.sintese)}</p>`
          + (pontos.length ? `<h4>Pontos para a próxima consulta</h4><ul class="reasons">${pontos.map(p => `<li>${esc(p)}</li>`).join("")}</ul>` : "")
          + `<p class="small muted">${porIa
            ? "Síntese redigida pela IA a partir dos registros acima; os números foram conferidos com os registros. Revise antes de usar."
            : "Síntese montada por regras a partir dos registros (IA não usada ou indisponível)."}</p>`;
        feedback("caso-longitudinal-mensagem", "");
      } catch (error) {
        feedback("caso-longitudinal-mensagem", error.message || "Não foi possível gerar o resumo agora.", "error");
      } finally {
        btn.disabled = false;
        btn.removeAttribute("aria-busy");
      }
    });
    $("caso-copiar-pec")?.addEventListener("click", async () => {
      if (exporting || !current) return;
      if (!["enfermeiro", "medico"].includes(sessaoAtual()?.perfil)) {
        feedback("pec-mensagem", "Só enfermagem ou médico(a) podem gerar a exportação para o PEC.", "error");
        return;
      }
      const btn = $("caso-copiar-pec");
      let copiedAutomatically = false;
      exporting = true;
      btn.disabled = true;
      btn.setAttribute("aria-busy", "true");
      btn.textContent = "Gerando texto SOAP…";
      if ($("pec-copia-manual")) $("pec-copia-manual").hidden = true;
      if ($("pec-texto")) $("pec-texto").value = "";
      feedback("pec-mensagem", "Gerando texto SOAP para registro manual no PEC…");
      try {
        const exported = await api(`/api/acolhe/fila/${encodeURIComponent(current.id)}/exportar`);
        const soap = typeof exported?.soap === "string" ? exported.soap : "";
        if (!soap.trim()) throw new Error("O serviço retornou um texto SOAP vazio. Tente novamente.");
        const ciap = exported.dados?.avaliacao?.ciap2;
        const ciapNote = ciap?.codigo
          ? ` O código CIAP-2 ${ciap.codigo} aparece apenas como sugestão condicionada à confirmação da equipe.`
          : "";
        let copied = false;
        if (navigator.clipboard?.writeText) {
          try {
            await navigator.clipboard.writeText(soap);
            copied = true;
          } catch { copied = false; }
        }
        if (copied) {
          copiedAutomatically = true;
          if ($("pec-copia-manual")) $("pec-copia-manual").hidden = true;
          if ($("pec-texto")) $("pec-texto").value = "";
          feedback("pec-mensagem", `Texto SOAP copiado para a área de transferência. Cole e registre manualmente no PEC.${ciapNote}`, "success");
        } else {
          if ($("pec-texto")) $("pec-texto").value = soap;
          if ($("pec-copia-manual")) $("pec-copia-manual").hidden = false;
          $("pec-texto")?.focus();
          $("pec-texto")?.select();
          feedback("pec-mensagem", `A cópia automática não ocorreu neste navegador. Selecione o texto SOAP abaixo e copie com Ctrl+C (ou toque e segure no celular) para registrar manualmente no PEC.${ciapNote}`);
        }
      } catch (error) {
        feedback("pec-mensagem", error.message, "error");
        $("pec-mensagem")?.focus();
      } finally {
        exporting = false;
        btn.disabled = false;
        btn.removeAttribute("aria-busy");
        btn.textContent = "Copiar para o PEC";
        if (copiedAutomatically) btn.focus?.();
      }
    });
    $("form-reclassificar").addEventListener("submit", async (event) => {
      event.preventDefault();
      if (!selected || changing || !current) return;
      const justification = $("justificativa").value.trim();
      const lowering = priorities.indexOf(selected) > priorities.indexOf(current.decisao.prioridade);
      if (lowering && justification.length < 10) {
        $("justificativa").setAttribute("aria-invalid", "true");
        updateJustificationHelp();
        feedback("reclassificar-mensagem", "Para baixar a prioridade, escreva uma justificativa com pelo menos 10 caracteres.", "error");
        $("justificativa").focus();
        return;
      }
      if (lowering && !["enfermeiro", "medico"].includes(sessaoAtual()?.perfil)) {
        feedback("reclassificar-mensagem", "Só enfermagem ou o médico podem baixar a prioridade.", "error");
        return;
      }
      changing = true;
      $("justificativa").removeAttribute("aria-invalid");
      $("confirmar-prioridade").disabled = true;
      $("confirmar-prioridade").setAttribute("aria-busy", "true");
      $("confirmar-prioridade").textContent = "Salvando…";
      document.querySelectorAll("[data-priority]").forEach((button) => { button.disabled = true; });
      feedback("reclassificar-mensagem", "Registrando reclassificação…");
      try {
        const result = await api(`/api/acolhe/${encodeURIComponent(current.id)}/reclassificar`, { nova_prioridade: selected, justificativa: justification || null });
        // A resposta confirma a gravação mesmo se uma consulta posterior ficar indisponível.
        Object.assign(current.decisao, {
          prioridade: result.para, local: result.local, ligar_192: result.ligar_192,
          elegivel_teleconsulta: result.elegivel_teleconsulta,
          orientar_presencial_pos_tele: result.orientar_presencial_pos_tele ?? current.decisao.orientar_presencial_pos_tele
        });
        current.status = "revisado";
        current.historico = [...(current.historico || []), { de: result.de, para: result.para, baixou: result.baixou, papel: result.papel, justificativa: justification || result.justificativa, quando: result.quando || new Date().toISOString() }];
        render(current);
        $("justificativa").value = "";
        updateJustificationHelp();
        feedback("reclassificar-mensagem", `Prioridade atualizada: ${priorityName(result.de)} → ${priorityName(result.para)}. Registro #${result.registro}.`, "success");
        $("reclassificar-mensagem")?.focus?.();
      } catch (error) {
        feedback("reclassificar-mensagem", error.message, "error");
        $("confirmar-prioridade").disabled = false;
        $("reclassificar-mensagem")?.focus();
      } finally {
        changing = false;
        $("confirmar-prioridade").removeAttribute("aria-busy");
        $("confirmar-prioridade").textContent = "Confirmar reclassificação";
        document.querySelectorAll("[data-priority]").forEach((button) => { button.disabled = false; });
      }
    });
    await selectCase("caso-mensagem", render);
  }

  // Check-in combinado com o paciente: fica no servidor; o link do paciente mostra a data e o silêncio vira busca ativa.
  function agendaHTML(item) {
    const a = item?.checkin_agendado;
    const ultimo = item?.ultimo_checkin;
    const quem = q => q === "paciente" ? "pelo paciente, no link" : q === "sistema" ? "pelo sistema (sem resposta)" : "pela equipe";
    const partes = [];
    if (a?.quando) {
      const respondido = a.respondido ?? !!a.respondido_em;
      const semResposta = a.sem_resposta ?? !!a.sem_resposta_em;
      partes.push(`<strong>Retorno agendado:</strong> ${esc(dateText(a.quando))}${a.nota ? ` · ${esc(a.nota)}` : ""} · ${respondido ? "respondido" : semResposta ? "sem resposta: busca ativa criada" : "aguardando resposta"}`);
    }
    if (ultimo) partes.push(`<strong>Último retorno:</strong> ${esc(checkins[ultimo.resposta] || ultimo.resposta)}, ${esc(quem(ultimo.quem))}${ultimo.quando ? ` em ${esc(dateText(ultimo.quando))}` : ""}`);
    return partes.length ? `<div class="note small">${partes.map(p => `<p>${p}</p>`).join("")}</div>` : "";
  }
  async function initTeleconsultation() {
    await window.AcolheTele({ $, api, esc, feedback, caseURL, dateText, badge, places, sessaoAtual, iaWarning, warningsHTML, reasonsHTML, gapsHTML, factsHTML, selectCase, agendaHTML, renderPreConsulta });
  }

  async function initFollowup() {
    let loading = false;
    let auditLoading = false;
    let allItems = [];
    let lastUpdated = "";
    let itemMap = new Map();
    const results = new Map();
    const reminderState = new Map();
    const reminderResults = new Map();
    const draftDetails = new Map();
    const pendingCards = new Set();
    let searchAnnounceTimer = null;
    const cancelSearchAnnounce = () => {
      if (searchAnnounceTimer) { clearTimeout(searchAnnounceTimer); searchAnnounceTimer = null; }
    };
    const filterSelect = $("acompanhar-filtro");
    const searchInput = $("acompanhar-busca");
    const clearFiltersBtn = $("acompanhar-limpar-filtros");
    const updatedNode = $("acompanhar-atualizada");
    const normSearch = (value) => String(value || "").toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").trim();
    const isOverdue = (item) => {
      const agenda = item?.checkin_agendado;
      return !!(agenda && !agenda.respondido && (agenda.sem_resposta || (agenda.quando && !Number.isNaN(new Date(agenda.quando).getTime()) && new Date(agenda.quando).getTime() <= Date.now())));
    };
    const needsAttention = (item) => item?.ultimo_checkin?.resposta === "piorou" || item?.ultimo_checkin?.resposta === "sem_resposta" || isOverdue(item);
    // Extrai só o booleano de avisos ligados e a data do último envio: nunca retém nem exibe endpoint/keys do push.
    function extractReminderState(detail) {
      if (!detail || typeof detail !== "object") return { known: false, ativo: false, enviadoEm: null };
      if (typeof detail.lembrete_ativo === "boolean") {
        return { known: true, ativo: detail.lembrete_ativo, enviadoEm: detail.lembrete_enviado_em || detail.lembrete?.enviado_em || null };
      }
      const inscricoes = detail.lembrete?.inscricoes;
      const ativo = Array.isArray(inscricoes) ? inscricoes.length > 0 : Boolean(detail.lembrete?.ativo);
      return { known: true, ativo, enviadoEm: detail.lembrete?.enviado_em || null };
    }
    function reminderBadgeHTML(state) {
      if (!state?.known) return '<span class="queue-marker">Avisos ligados: não verificado</span>';
      const label = state.ativo ? "Avisos ligados: sim" : "Avisos ligados: não";
      const sent = state.enviadoEm ? ` <span class="small muted">· Último envio: ${esc(dateText(state.enviadoEm))}</span>` : "";
      const note = !state.ativo ? '<span class="small muted followup-reminder-hint">O paciente ainda não ativou avisos no link do atendimento.</span>' : "";
      return `<span class="queue-marker${state.ativo ? " neutro" : ""}" data-reminder-state>${esc(label)}</span>${sent}${note}`;
    }
    function followupMarkersHTML(item) {
      const ultimo = item.ultimo_checkin;
      const atrasado = isOverdue(item);
      const menor18 = item.paciente?.idade != null && Number(item.paciente.idade) < 18;
      const tags = [
        [ultimo?.resposta === "piorou", "critico", "Check-in: piorou"],
        [atrasado || ultimo?.resposta === "sem_resposta", "critico", atrasado ? "Check-in atrasado (busca ativa)" : "Sem resposta (busca ativa)"],
        [menor18, "atencao", "Menor de 18 anos"],
        [item.aviso_fora_da_linha, "atencao", item.aviso_fora_da_linha],
        [item.barreira, "atencao", item.barreira && `Barreira: ${item.barreira}`]
      ].filter(([show]) => show).map(([, tone, text]) => `<span class="queue-marker ${tone}">${esc(text)}</span>`).join("");
      return tags ? `<div class="followup-markers">${tags}</div>` : "";
    }
    function matchesFollowup(item, filter, query) {
      if (filter === "atencao" && !needsAttention(item)) return false;
      const rem = reminderState.get(item.id);
      if (filter === "avisos_sim" && !rem?.ativo) return false;
      if (filter === "avisos_nao" && (!rem?.known || rem.ativo)) return false;
      if (!query) return true;
      const cleanTerm = query.replace(/^#/, "");
      const haystack = normSearch([
        item.id,
        `#${item.id}`,
        item.paciente?.nome,
        item.paciente?.sexo_rotulo,
        places[item.local],
        authors[item.quem_preenche],
        item.aviso_fora_da_linha,
        item.barreira
      ].filter(Boolean).join(" "));
      return haystack.includes(query) || (cleanTerm && haystack.includes(cleanTerm));
    }
    function renderCases(focusCaseId = null, announceFilter = false) {
      const listNode = $("acompanhamento-lista");
      const filter = filterSelect?.value || "";
      const query = normSearch(searchInput?.value);
      const hasFilter = Boolean(filter || query);
      if (clearFiltersBtn) clearFiltersBtn.hidden = !hasFilter;
      const visible = allItems.filter((item) => matchesFollowup(item, filter, query));
      itemMap = new Map(visible.map((item, index) => [String(index), item]));
      if (visible.length) {
        listNode.innerHTML = visible.map((item, index) => {
          const rem = reminderState.get(item.id) || { known: false, ativo: false, enviadoEm: null };
          const remRes = reminderResults.get(item.id);
          const pessoa = item.paciente || {};
          const lastResp = item.ultimo_checkin?.resposta || "";
          const identity = [pessoa.nome ? `${pessoa.nome} · #${item.id}` : `Caso #${item.id}`, pessoa.idade == null ? "" : `${pessoa.idade} anos`, pessoa.sexo_rotulo || ""].filter(Boolean).join(", ");
          const savedDetail = draftDetails.get(item.id) || "";
          const cardClass = queueClass(item);
          return `<article class="queue-card ${queueCategories.includes(cardClass) ? cardClass : ""}" data-case-index="${index}"><div class="queue-card-top"><h3><a data-followup-case="${esc(item.id)}" href="${esc(caseURL("caso", item.id))}">${esc(identity)}</a></h3>${badge(cardClass)}</div><p class="small muted">${esc(places[item.local] || item.local || "Local a definir")} · ${esc(authors[item.quem_preenche] || item.quem_preenche || "Não informado")} · ${esc(statusAtendimento(item.status))}</p>${followupMarkersHTML(item)}${agendaHTML(item)}<div class="followup-reminder"><div class="followup-reminder-status" data-reminder-info>${reminderBadgeHTML(rem)}</div><button type="button" class="secondary" data-send-reminder="true">Enviar lembrete ao celular</button></div><p class="feedback${remRes?.type ? ` ${remRes.type}` : ""}" data-reminder-result role="status" aria-live="polite">${esc(remRes?.text || "")}</p>${(item.tarefas || []).length ? `<details class="follow-tasks"><summary>Últimas tarefas (${item.tarefas.length})</summary><ul class="reasons">${item.tarefas.map(t => `<li><strong>${esc(t.tarefa)}</strong><span class="source">Para: ${esc(t.para || "equipe")}</span></li>`).join("")}</ul></details>` : ""}<div class="follow-detail"><label for="detalhe-${index}">Detalhe do retorno (opcional)</label><input id="detalhe-${index}" data-detail-case="${esc(item.id)}" value="${esc(savedDetail)}" maxlength="500" placeholder="Ex.: dificuldade de transporte"></div><div class="checkin-actions" role="group" aria-label="Registrar retorno por telefone ou visita do caso ${esc(item.id)}">${Object.entries(checkins).map(([key, label]) => `<button type="button" class="secondary" data-checkin="${key}" aria-pressed="${String(lastResp === key)}">${esc(label)}</button>`).join("")}</div><p class="feedback${results.has(item.id) ? " success" : ""}" data-checkin-result role="status" aria-live="polite">${esc(results.get(item.id) || "")}</p></article>`;
        }).join("");
      } else if (hasFilter && allItems.length) {
        listNode.innerHTML = '<div class="empty"><h3>Nenhum caso encontrado com estes filtros</h3><p>Altere a busca ou limpe os filtros para ver todos os casos em acompanhamento.</p><button type="button" class="secondary" data-clear-followup-filter="true">Limpar filtros</button></div>';
      } else {
        listNode.innerHTML = '<div class="empty"><h3>Nenhum caso para acompanhar</h3><p>Crie um acolhimento ou carregue os quatro exemplos na área da equipe.</p><a class="button secondary" href="equipe.html">Ir para a área da equipe</a></div>';
      }
      if (lastUpdated) {
        const atencaoCount = allItems.filter(needsAttention).length;
        const countSummary = hasFilter
          ? `Exibindo ${visible.length} de ${allItems.length} caso(s)`
          : `${allItems.length} caso(s)${atencaoCount ? ` (${atencaoCount} precisa(m) de atenção)` : ""}`;
        const summaryLine = `${countSummary}. Atualizado às ${lastUpdated}. As respostas do paciente pelo link entram sozinhas; use os botões para enviar lembrete ou registrar retorno.`;
        if (updatedNode) updatedNode.textContent = summaryLine;
        else feedback("acompanhar-mensagem", summaryLine);
        if (announceFilter) {
          feedback("acompanhar-mensagem", hasFilter
            ? `Filtro aplicado: exibindo ${visible.length} de ${allItems.length} caso(s).`
            : `Filtros limpos. ${allItems.length} caso(s) em acompanhamento.`);
        }
      }
      if (focusCaseId != null) {
        const target = listNode.querySelector?.(`[data-followup-case="${focusCaseId}"]`);
        target?.focus?.({ preventScroll: true });
      }
    }
    async function audit(manual = false) {
      if (auditLoading) return;
      const auditUpdatedNode = $("auditoria-atualizada");
      if (sessaoAtual()?.perfil === "acs") {
        $("atualizar-auditoria").hidden = true;
        $("auditoria-integridade").replaceChildren();
        $("auditoria-registros").replaceChildren();
        if (auditUpdatedNode) auditUpdatedNode.textContent = "";
        feedback("auditoria-mensagem", "A auditoria é restrita à enfermagem e ao médico(a). Você pode acompanhar casos, registrar retornos e enviar lembretes normalmente.");
        return;
      }
      const auditBtn = $("atualizar-auditoria");
      let hadError = false;
      auditBtn.hidden = false;
      auditLoading = true;
      auditBtn.disabled = true;
      auditBtn.setAttribute("aria-busy", "true");
      if (manual) {
        auditBtn.textContent = "Atualizando…";
        feedback("auditoria-mensagem", "Conferindo integridade dos registros…");
      }
      try {
        const response = await api("/api/auditoria");
        $("auditoria-integridade").innerHTML = `<div class="audit-integrity${response.integro ? "" : " broken"}">${response.integro ? "✓ Cadeia de auditoria íntegra (hash verificado)" : "! Cadeia de auditoria com falha de integridade"}</div>`;
        const records = (response.registros || []).slice(-30).reverse();
        $("auditoria-registros").innerHTML = records.length ? records.map((record) => {
          const fullHash = record.hash || "";
          const shortHash = fullHash ? (fullHash.length > 14 ? `${fullHash.slice(0, 12)}…` : fullHash) : "não informado";
          return `<article class="audit-entry"><strong>${esc(auditLabels[record.evento || record.acao] || (record.evento || record.acao || "Registro").replaceAll("_", " "))}</strong><p>${esc(dateText(record.quando || record.criado))} · ${esc(record.usuario || "sistema")}</p><code${fullHash ? ` title="${esc(fullHash)}"` : ""}>Código: ${esc(shortHash)}</code><details><summary>Ver detalhes técnicos do registro</summary><pre>${esc(JSON.stringify(record, null, 2))}</pre></details></article>`;
        }).join("") : '<p class="small muted">Nenhum registro de auditoria.</p>';
        const stamp = `Atualizado às ${new Date().toLocaleTimeString("pt-BR")}.`;
        if (auditUpdatedNode) {
          auditUpdatedNode.textContent = stamp;
          feedback("auditoria-mensagem", manual ? "Auditoria atualizada." : "");
        } else {
          feedback("auditoria-mensagem", stamp);
        }
      } catch (error) {
        hadError = true;
        if (auditUpdatedNode) auditUpdatedNode.textContent = "";
        feedback("auditoria-mensagem", `${error.message} A integridade não foi verificada nesta tentativa.`, "error");
        $("auditoria-integridade").replaceChildren();
        if (manual) $("auditoria-mensagem")?.focus?.();
      } finally {
        auditLoading = false;
        auditBtn.disabled = false;
        auditBtn.removeAttribute("aria-busy");
        auditBtn.textContent = "Atualizar agora";
        if (manual && !hadError && !auditBtn.hidden) auditBtn.focus?.();
      }
    }
    async function loadCases(manual = false, focusCaseId = null) {
      if (loading) return;
      loading = true;
      let hadError = false;
      const refreshBtn = $("atualizar-acompanhamento");
      const listNode = $("acompanhamento-lista");
      refreshBtn.disabled = true;
      refreshBtn.setAttribute("aria-busy", "true");
      listNode.setAttribute("aria-busy", "true");
      if (manual) {
        refreshBtn.textContent = "Atualizando…";
        feedback("acompanhar-mensagem", "Atualizando casos em acompanhamento…");
      }
      try {
        const items = await api("/api/acolhe/fila?incluir_concluidos=true");
        const needDetail = items.filter((item) => typeof item.lembrete_ativo !== "boolean" && !item.lembrete);
        if (needDetail.length) {
          const settled = await Promise.allSettled(
            needDetail.map((item) => apiOnce(`/api/acolhe/${encodeURIComponent(item.id)}`))
          );
          needDetail.forEach((item, idx) => {
            const res = settled[idx];
            if (res.status === "fulfilled") reminderState.set(item.id, extractReminderState(res.value));
            else if (!reminderState.has(item.id)) reminderState.set(item.id, { known: false, ativo: false, enviadoEm: null });
          });
        }
        items.forEach((item) => {
          if (typeof item.lembrete_ativo === "boolean" || item.lembrete) {
            reminderState.set(item.id, extractReminderState(item));
          }
        });
        allItems = items;
        lastUpdated = new Date().toLocaleTimeString("pt-BR");
        renderCases(focusCaseId);
        if (updatedNode) feedback("acompanhar-mensagem", manual ? "Casos em acompanhamento atualizados." : "");
      } catch (error) {
        hadError = true;
        feedback("acompanhar-mensagem", `${error.message} ${allItems.length ? "Os dados abaixo são da última atualização bem-sucedida." : "Use Atualizar agora para tentar novamente."}`, "error");
        if (!allItems.length) {
          listNode.innerHTML = '<div class="empty"><h3>Não foi possível carregar os casos</h3><p>Confira a conexão e tente atualizar novamente.</p><button type="button" class="secondary" data-retry-followup="true">Tentar novamente</button></div>';
        }
        if (manual) $("acompanhar-mensagem")?.focus?.();
      } finally {
        loading = false;
        refreshBtn.disabled = pendingCards.size > 0;
        refreshBtn.removeAttribute("aria-busy");
        listNode.removeAttribute("aria-busy");
        refreshBtn.textContent = "Atualizar agora";
        if (manual && !hadError && focusCaseId == null && !refreshBtn.disabled) refreshBtn.focus?.();
      }
    }
    function clearFollowupFilters() {
      cancelSearchAnnounce();
      if (filterSelect) filterSelect.value = "";
      if (searchInput) searchInput.value = "";
      renderCases(null, true);
      filterSelect?.focus?.();
    }
    const announceFollowupSearch = () => {
      cancelSearchAnnounce();
      const filter = filterSelect?.value || "";
      const query = normSearch(searchInput?.value);
      const hasFilter = Boolean(filter || query);
      const visibleCount = allItems.filter((item) => matchesFollowup(item, filter, query)).length;
      feedback("acompanhar-mensagem", hasFilter
        ? `Busca aplicada: exibindo ${visibleCount} de ${allItems.length} caso(s).`
        : `Busca limpa. ${allItems.length} caso(s) em acompanhamento.`);
    };
    $("acompanhamento-lista").addEventListener("input", (event) => {
      const input = event.target?.closest?.("[data-detail-case]");
      if (!input) return;
      const caseId = input.dataset.detailCase;
      if (input.value) draftDetails.set(caseId, input.value);
      else draftDetails.delete(caseId);
    });
    $("acompanhamento-lista").addEventListener("click", async (event) => {
      if (event.target?.closest?.("[data-clear-followup-filter]")) {
        clearFollowupFilters();
        return;
      }
      if (event.target?.closest?.("[data-retry-followup]")) {
        await loadCases(true);
        await audit();
        return;
      }
      const reminderBtn = event.target?.closest?.("[data-send-reminder]");
      if (reminderBtn) {
        const card = reminderBtn.closest("[data-case-index]");
        const item = itemMap.get(card?.dataset.caseIndex);
        if (!item || pendingCards.has(item.id)) return;
        const infoNode = card.querySelector("[data-reminder-info]");
        const resultNode = card.querySelector("[data-reminder-result]");
        pendingCards.add(item.id);
        $("atualizar-acompanhamento").disabled = true;
        card.querySelectorAll("button").forEach((b) => { b.disabled = true; });
        reminderBtn.setAttribute("aria-busy", "true");
        reminderBtn.textContent = "Enviando lembrete…";
        resultNode.className = "feedback";
        resultNode.textContent = "Enviando lembrete ao celular do paciente…";
        try {
          const res = await api(`/api/acolhe/${encodeURIComponent(item.id)}/lembrete`, {});
          const nextState = { known: true, ativo: res.ativo ?? true, enviadoEm: res.enviado_em || new Date().toISOString() };
          reminderState.set(item.id, nextState);
          if (infoNode) infoNode.innerHTML = reminderBadgeHTML(nextState);
          const sentCount = Number(res.enviados) || 1;
          const message = `Lembrete enviado para ${sentCount} aparelho(s). O celular exibe apenas o aviso padrão, sem dados clínicos.`;
          reminderResults.set(item.id, { text: message, type: "success" });
          resultNode.className = "feedback success";
          resultNode.textContent = message;
          await audit();
        } catch (error) {
          let message = error.message;
          if (error.status === 409) {
            const nextState = { known: true, ativo: false, enviadoEm: reminderState.get(item.id)?.enviadoEm || null };
            reminderState.set(item.id, nextState);
            if (infoNode) infoNode.innerHTML = reminderBadgeHTML(nextState);
          } else if (error.status === 502 && !message) {
            message = "O serviço de avisos do celular não respondeu. Tente de novo ou ligue para o paciente.";
          }
          reminderResults.set(item.id, { text: message, type: "error" });
          resultNode.className = "feedback error";
          resultNode.textContent = message;
        } finally {
          pendingCards.delete(item.id);
          card.querySelectorAll("button").forEach((b) => { b.disabled = false; });
          reminderBtn.removeAttribute("aria-busy");
          reminderBtn.textContent = "Enviar lembrete ao celular";
          $("atualizar-acompanhamento").disabled = pendingCards.size > 0;
          reminderBtn.focus?.();
        }
        return;
      }
      const button = event.target?.closest?.("[data-checkin]");
      if (!button) return;
      const card = button.closest("[data-case-index]");
      const item = itemMap.get(card?.dataset.caseIndex);
      if (!item || pendingCards.has(item.id)) return;
      const resultNode = card.querySelector("[data-checkin-result]");
      const response = button.dataset.checkin;
      const originalLabel = checkins[response] || button.textContent;
      let reloadedList = false;
      pendingCards.add(item.id);
      // Mantém os índices de casos estáveis durante a gravação.
      $("atualizar-acompanhamento").disabled = true;
      card.querySelectorAll("button").forEach((b) => { b.disabled = true; });
      button.setAttribute("aria-busy", "true");
      button.textContent = "Registrando…";
      resultNode.className = "feedback";
      resultNode.textContent = "Registrando check-in…";
      try {
        const detailInput = card.querySelector("input");
        const result = await api(`/api/acolhe/${encodeURIComponent(item.id)}/checkin`, { resposta: response, detalhe: detailInput?.value?.trim() || null });
        draftDetails.delete(item.id);
        if (detailInput) detailInput.value = "";
        const message = `${checkins[response]}: ${actions[result.acao] || result.acao}`;
        results.set(item.id, message);
        item.ultimo_checkin = { resposta: response, quem: "equipe", quando: new Date().toISOString() };
        card.querySelectorAll("[data-checkin]").forEach((b) => b.setAttribute?.("aria-pressed", String(b.dataset?.checkin === response)));
        resultNode.className = "feedback success";
        resultNode.textContent = message;
        if (result.acao === "volta_para_fila_prioritario" && priorities.indexOf(item.prioridade) > 1) {
          item.prioridade = "prioritario";
          card.className = "queue-card prioritario";
          card.querySelector(".badge").outerHTML = badge("prioritario");
        }
        if (item.checkin_agendado && ["melhorou", "igual", "piorou"].includes(response)) {
          item.checkin_agendado = { ...item.checkin_agendado, respondido: true, sem_resposta: false };
        }
        await audit();
        if (result.acao !== "segue_acompanhamento") { reloadedList = true; pendingCards.delete(item.id); await loadCases(false, item.id); }  // tarefas e local novos aparecem sem F5, preservando o foco
        else { renderCases(item.id); }
      } catch (error) { resultNode.className = "feedback error"; resultNode.textContent = error.message; }
      finally {
        pendingCards.delete(item.id);
        card.querySelectorAll("button").forEach((b) => { b.disabled = false; });
        button.removeAttribute("aria-busy");
        button.textContent = originalLabel;
        $("atualizar-acompanhamento").disabled = pendingCards.size > 0;
        if (!reloadedList) button.focus?.();
      }
    });
    clearFiltersBtn?.addEventListener("click", clearFollowupFilters);
    filterSelect?.addEventListener("change", () => { cancelSearchAnnounce(); renderCases(null, true); });
    searchInput?.addEventListener("input", () => {
      renderCases(null, false);
      cancelSearchAnnounce();
      searchAnnounceTimer = setTimeout(announceFollowupSearch, 500);
    });
    searchInput?.addEventListener("search", () => { renderCases(null, false); announceFollowupSearch(); });
    searchInput?.addEventListener("keydown", (event) => {
      if (event.key === "Enter") { event.preventDefault(); renderCases(null, false); announceFollowupSearch(); }
    });
    window.addEventListener("pagehide", cancelSearchAnnounce, { once: true });
    $("atualizar-acompanhamento").addEventListener("click", async () => {
      if (pendingCards.size) return;
      cancelSearchAnnounce();
      await loadCases(true);
      await audit(false);
    });
    $("atualizar-auditoria").addEventListener("click", () => audit(true));
    await loadCases();
    await audit();
  }

  function dispositivoComputador() {
    const nav = typeof navigator !== "undefined" ? navigator : null;
    if (!nav) return false;
    if (typeof nav.userAgentData?.mobile === "boolean") return !nav.userAgentData.mobile;
    const ua = String(nav.userAgent || "");
    if (!ua) return false;
    return !/Android|iPhone|iPod|Windows Phone|Mobile|BlackBerry|IEMobile|Opera Mini/i.test(ua);
  }

  function initSamu192DesktopGuard() {
    if (typeof document === "undefined" || !document.addEventListener) return;
    let trigger = null;
    function obterDialogo() {
      let dlg = document.getElementById("aviso-192-computador");
      if (dlg) return dlg;
      dlg = document.createElement("dialog");
      dlg.id = "aviso-192-computador";
      dlg.className = "login-dialog samu-desktop-dialog";
      dlg.setAttribute("aria-labelledby", "aviso-192-titulo");
      dlg.setAttribute("aria-describedby", "aviso-192-texto");
      dlg.innerHTML = `<h2 id="aviso-192-titulo">Ligue 192 pelo celular</h2>
        <p id="aviso-192-texto">Este botão não funciona para fazer ligações no computador. Pegue um <strong>celular</strong> ou <strong>telefone fixo</strong> e disque <strong>192</strong> (SAMU) agora.</p>
        <p class="small muted">Se não puder ligar agora, peça ajuda a alguém próximo ou procure a UPA ou pronto-socorro mais próximo.</p>
        <div class="modal-actions">
          <button type="button" id="aviso-192-fechar">Entendi</button>
        </div>`;
      document.body.appendChild(dlg);
      dlg.querySelector("#aviso-192-fechar")?.addEventListener("click", () => dlg.close?.());
      dlg.addEventListener("close", () => { trigger?.focus?.(); trigger = null; });
      dlg.addEventListener("click", (ev) => { if (ev.target === dlg) dlg.close?.(); });
      return dlg;
    }
    document.addEventListener("click", (event) => {
      const link = event.target?.closest?.('a[href="tel:192"]');
      if (!link || !dispositivoComputador()) return;
      event.preventDefault();
      trigger = link;
      const dlg = obterDialogo();
      if (typeof dlg.showModal === "function") {
        if (!dlg.open) dlg.showModal();
      } else {
        dlg.setAttribute("open", "");
      }
      dlg.querySelector("#aviso-192-fechar")?.focus?.();
    });
  }

  header();
  initSamu192DesktopGuard();
  const initialize = { inicio: initHome, equipe: initTeam, paciente: initPatient, cuidado: initCare, fila: initQueue, caso: initReview, teleconsulta: initTeleconsultation, acompanhamento: initFollowup, painel: () => window.AcolhePainel({ $, api, esc, feedback, priorityName, badge, sessaoAtual, entrar, dateText }) }[page];
  if (initialize) initialize().catch((error) => {
    // Última proteção para falhas inesperadas sem apagar o restante da navegação.
    const message = document.createElement("p");
    message.className = "feedback error";
    message.setAttribute("role", "alert");
    message.textContent = `Não foi possível abrir esta tela. Atualize a página para tentar novamente. ${error.message}`;
    $("conteudo").prepend(message);
  });
})();
