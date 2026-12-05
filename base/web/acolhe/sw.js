// Service worker do AcolheAPS: só mostra o lembrete do check-in.
// O servidor da UBS manda um push SEM conteúdo; o texto abaixo é fixo e não tem nenhum dado pessoal.
self.addEventListener("push", (event) => {
  event.waitUntil(self.registration.showNotification("AcolheAPS · sua UBS", {
    body: "A equipe da sua UBS quer saber como você está. Toque para responder. Em urgência, ligue 192.",
    tag: "acolhe-checkin",
    renotify: true,
    requireInteraction: true,
    lang: "pt-BR",
    icon: "marca/icon-192.png",
    badge: "marca/favicon-32.png",
  }));
});

self.addEventListener("notificationclick", (event) => {
  event.notification.close();
  const destino = new URL("cuidado.html", self.registration.scope).href;
  event.waitUntil((async () => {
    const abertas = await self.clients.matchAll({ type: "window", includeUncontrolled: true });
    const aba = abertas.find((c) => c.url.includes("cuidado.html"));
    if (aba) { await aba.focus(); return aba.navigate(destino); }
    return self.clients.openWindow(destino);
  })());
});
