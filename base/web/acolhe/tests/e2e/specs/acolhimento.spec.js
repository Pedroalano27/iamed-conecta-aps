const { expect, test } = require('@playwright/test');
const { app, openQuestionnaire, postResponse } = require('../acolhimento');
const { loginStaff, monitor } = require('../teleconsulta');

const chatPath = '/api/conversa/acolhimento';
const report = 'Meu remédio acabou faz 4 dias.';
const followUp = 'Desde ontem, estou tentando renovar a receita.';
const north = 'UBS Demo Norte';
const center = 'UBS Demo Centro';

for (const mobile of [false, true]) {
  test.describe(mobile ? 'Celular 360×740' : 'Desktop', () => {
    if (mobile) test.use({ viewport: { width: 360, height: 740 }, isMobile: true, hasTouch: true });

    test('3. Acolhimento guiado, confirmação e revisão com evidência', async ({ browser, page, baseURL }, info) => {
      const patientLog = monitor(page);
      const capture = (screen, name) => screen.screenshot({ path: info.outputPath(`${name}.png`) });
      const activate = async locator => {
        if (!mobile) return locator.click();
        await locator.scrollIntoViewIfNeeded();
        await expect(locator).toBeInViewport({ ratio: 1 });
        await locator.tap();
      };
      const press = selector => activate(page.locator(selector));

      const episode = await test.step('Preencher o formulário e conversar com o assistente', async () => {
        const questions = await openQuestionnaire(page, press, { ubs: mobile ? undefined : 'norte' });
        if (!mobile) await expect(page.locator('#ubs-paciente')).toContainText(north);
        const greeting = postResponse(page, chatPath);
        for (const question of questions) {
          await expect(page.locator('#pergunta-titulo')).toHaveText(question.texto);
          await press('[data-resposta="nao"]');
        }
        expect((await greeting).ok()).toBe(true);
        const chat = page.locator('#conversa-log');
        for (const answer of [report, followUp]) {
          await page.locator('#conversa-texto').fill(answer);
          const [turn] = await Promise.all([postResponse(page, chatPath), press('#conversa-enviar')]);
          expect(turn.ok()).toBe(true);
          const reply = await turn.json();
          expect(reply.confirmar).toBeNull();
          await expect(chat.locator('.chat-pessoa').last()).toContainText(answer);
          await expect(chat.locator('.chat-assistente').last()).toContainText(reply.resposta);
        }
        await capture(page, '01-conversa-guiada');

        await page.locator('#pa').fill('130x80');
        await page.locator('#dias').fill('30');
        const [registration] = await Promise.all([
          postResponse(page, '/api/acolhe/entrada'),
          press('#enviar-entrada'),
        ]);
        expect(registration.ok()).toBe(true);
        expect(registration.request().postDataJSON()).toMatchObject({
          relato: `${report}\n${followUp}`,
          ...(mobile ? {} : { ubs: north }),
        });
        const created = await registration.json();
        expect(created).toMatchObject({
          prioridade: 'no_dia', ligar_192: false, erro_ia: null, ubs: mobile ? center : north,
        });
        return created;
      });

      await test.step('Confirmar o fato e abrir o link pessoal', async () => {
        await expect(page.locator('#resposta-titulo')).toHaveText('Foi isso que você quis dizer?');
        const factIndex = episode.fatos_para_confirmar.findIndex(fact => fact.campo === 'sem_remedio');
        expect(factIndex).toBeGreaterThanOrEqual(0);
        const card = page.locator(`[data-fact="${factIndex}"]`);
        await expect(card.getByRole('heading')).toHaveText(episode.fatos_para_confirmar[factIndex].rotulo);
        const confirm = card.locator('[data-action="confirmar"]');
        const [saved] = await Promise.all([
          postResponse(page, `/api/acolhe/${episode.id}/fatos`),
          activate(confirm),
        ]);
        expect(saved.ok()).toBe(true);
        expect(saved.request().postDataJSON()).toMatchObject({ campo: 'sem_remedio', acao: 'confirmar' });
        await expect(confirm).toHaveAttribute('aria-pressed', 'true');
        await confirm.scrollIntoViewIfNeeded();
        await capture(page, '02-fato-confirmado');

        const link = page.locator('#meu-cuidado');
        await expect(link).toHaveAttribute('href', /^cuidado\.html#[\w-]{40,80}$/);
        await activate(link);
        await expect(page.locator('#estado-titulo')).toHaveText('A equipe está conferindo');
        await expect(page.locator('#cuidado-estado')).toBeVisible();
        await capture(page, '03-link-pessoal');
      });

      const staffContext = await browser.newContext({ baseURL, serviceWorkers: 'block' });
      try {
        const staff = await staffContext.newPage();
        const staffLog = monitor(staff);
        await test.step('Revisar o relato na fila da enfermagem', async () => {
          await loginStaff(staff, 'enfermeiro', episode.ubs);
          const row = staff.locator(`[data-queue-link="${episode.id}"]`);
          await expect(row).toContainText('Aguardando revisão');
          await capture(staff, '04-caso-na-fila');
          await row.click();
          await staff.locator('#detalhes-evidencias > summary').click();
          const mark = staff.locator('#relato-mascarado mark[data-fields*="sem_remedio"]');
          await expect(mark).toBeVisible();
          expect(report.toLocaleLowerCase('pt-BR')).toContain((await mark.innerText()).toLocaleLowerCase('pt-BR'));
          await mark.scrollIntoViewIfNeeded();
          await capture(staff, '05-evidencia-grifada');
        });

        await test.step('Bloquear redução sem justificativa e registrar redução justificada', async () => {
          const reclassifyPath = `/api/acolhe/${episode.id}/reclassificar`;
          const attempts = [];
          staff.on('request', request => {
            if (request.method() === 'POST' && new URL(request.url()).pathname === reclassifyPath) attempts.push(request);
          });
          const justification = staff.locator('#justificativa');
          const submit = staff.locator('#confirmar-prioridade');
          await staff.locator('[data-priority="programado"]').click();
          await submit.click();
          await expect(justification).toBeFocused();
          expect(await justification.evaluate(field => field.validity.valueMissing)).toBe(true);
          expect(attempts).toHaveLength(0);
          await capture(staff, '06-reducao-sem-justificativa-bloqueada');

          const reason = 'Revisão de um caso fictício pela enfermagem no ensaio F11.';
          await justification.fill(reason);
          const [saved] = await Promise.all([postResponse(staff, reclassifyPath), submit.click()]);
          expect(saved.ok()).toBe(true);
          expect(await saved.json()).toMatchObject({ de: 'no_dia', para: 'programado', baixou: true });
          await expect(staff.locator('#reclassificar-mensagem')).toContainText('Prioridade atualizada');
          await staff.locator('summary').filter({ hasText: 'Histórico do caso' }).click();
          await expect(staff.locator('#historico')).toContainText(reason);
          await capture(staff, '07-reducao-justificada');
        });
        expect(staffLog.errors, 'Erros na revisão da enfermagem').toEqual([]);
      } finally {
        await staffContext.close();
      }
      if (!mobile) {
        await test.step('Conferir que o caso da UBS Norte fica fora da fila do Centro', async () => {
          const centerContext = await browser.newContext({ baseURL, serviceWorkers: 'block' });
          try {
            const staff = await centerContext.newPage();
            const log = monitor(staff);
            const queue = await loginStaff(staff, 'enfermeiro', center);
            const ids = (await queue.json()).map(row => row.id);
            expect(ids).not.toContain(episode.id);
            await expect(staff.locator('#fila-atualizada')).toContainText('Atualizado às');
            await expect(staff.locator(`[data-queue-link="${episode.id}"]`)).toHaveCount(0);
            await capture(staff, '08-fila-centro-sem-caso-da-norte');
            expect(log.errors).toEqual([]);
          } finally {
            await centerContext.close();
          }
        });
      }
      expect(patientLog.errors, 'Erros no acolhimento do paciente').toEqual([]);
    });
  });
}
