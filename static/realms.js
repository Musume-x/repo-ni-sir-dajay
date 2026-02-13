function realmPostJson(url, payload) {
  return fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload || {}),
  }).then(async (res) => {
    let data = {};
    try {
      data = await res.json();
    } catch (e) {}
    return { ok: res.ok && data.ok, data };
  });
}

function attachTicketButtons() {
  const buttons = document.querySelectorAll("[data-ticket-button]");
  buttons.forEach((btn) => {
    btn.addEventListener("click", async (e) => {
      e.preventDefault();
      e.stopPropagation();

      const realm = btn.getAttribute("data-realm");
      const title = btn.getAttribute("data-title");
      const price = parseFloat(btn.getAttribute("data-price") || "0");

      const label = btn.textContent;
      btn.disabled = true;
      btn.textContent = "Booking…";

      const { ok } = await realmPostJson("/api/purchase", {
        realm,
        title,
        price,
      });

      btn.disabled = false;
      btn.textContent = label;

      if (!ok) {
        alert("Could not complete booking. Please try again.");
        return;
      }

      window.location.href = "/wallet";
    });
  });
}

document.addEventListener("DOMContentLoaded", attachTicketButtons);

