const { expect, test } = require('@playwright/test');
const { confirmAlarm } = require('../acolhimento');
const { monitor } = require('../teleconsulta');

for (const mobile of [false, true]) {
  test.describe(mobile ? 'Celular 360×740' : 'Desktop', () => {
    if (mobile) test.use({ viewport: { width: 360, height: 740 }, isMobile: true, hasTouch: true });

    test('2. Alarme mostra 192 antes de enviar e sem chamar a IA', async ({ page }, info) => {
      const log = monitor(page);
      await confirmAlarm(page, (screen, name) => screen.screenshot({ path: info.outputPath(`${name}.png`) }), { mobile });
      expect(log.errors).toEqual([]);
    });
  });
}
