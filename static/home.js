function $(id) {
  return document.getElementById(id);
}

async function postJson(url, payload) {
  const res = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload || {}),
  });
  const data = await res.json().catch(() => ({}));
  return { res, data };
}

document.addEventListener("DOMContentLoaded", () => {
  const shell = $("homeShell");
  requestAnimationFrame(() => {
    if (shell) shell.classList.add("ready");
  });

  const logoutBtn = $("logoutBtn");
  if (logoutBtn) {
    logoutBtn.addEventListener("click", async () => {
      await postJson("/api/logout");
      window.location.href = "/";
    });
  }

  const seeMoreBtn = $("seeMoreBtn");
  if (seeMoreBtn) {
    seeMoreBtn.addEventListener("click", () => {
      // Small transition before navigating to landing page.
      if (shell) shell.classList.remove("ready");
      setTimeout(() => {
        window.location.href = "/landing";
      }, 220);
    });
  }
});

