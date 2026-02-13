function $(id) {
  return document.getElementById(id);
}

function showError(message) {
  const el = $("formError");
  if (!el) return;
  el.textContent = message || "";
}

function showTransition(name) {
  const overlay = $("loginTransition");
  const nameEl = $("loginTransitionName");
  const phaseWelcome = $("loginPhaseWelcome");
  const phaseCta = $("loginPhaseCta");

  if (nameEl) nameEl.textContent = name || "Guest";
  if (!overlay) return;

  overlay.classList.add("show");

  if (phaseWelcome && phaseCta) {
    phaseWelcome.classList.remove("visible");
    phaseCta.classList.remove("visible");

    // 1) Show welcome with user name.
    setTimeout(() => {
      phaseWelcome.classList.add("visible");
    }, 500);

    // 2) Transition into CTA.
    setTimeout(() => {
      phaseWelcome.classList.remove("visible");
      phaseCta.classList.add("visible");
    }, 2100);
  }
}

async function postJson(url, payload) {
  const res = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const data = await res.json().catch(() => ({}));
  return { res, data };
}

function errorMessage(code) {
  switch (code) {
    case "missing_fields":
      return "Please fill in all fields.";
    case "password_too_short":
      return "Password must be at least 6 characters.";
    case "email_already_registered":
      return "That email is already registered. Try logging in.";
    case "invalid_credentials":
      return "Invalid email or password.";
    default:
      return "Something went wrong. Please try again.";
  }
}

async function handleLoginSubmit(e) {
  e.preventDefault();
  showError("");

  const email = (document.querySelector('input[name="email"]')?.value || "").trim();
  const password = document.querySelector('input[name="password"]')?.value || "";

  const { res, data } = await postJson("/api/login", { email, password });
  if (!res.ok || !data.ok) {
    showError(errorMessage(data.error));
    return;
  }

  showTransition(data.user?.name);
}

async function handleRegisterSubmit(e) {
  e.preventDefault();
  showError("");

  const name = (document.querySelector('input[name="name"]')?.value || "").trim();
  const email = (document.querySelector('input[name="email"]')?.value || "").trim();
  const password = document.querySelector('input[name="password"]')?.value || "";

  const { res, data } = await postJson("/api/register", { name, email, password });
  if (!res.ok || !data.ok) {
    showError(errorMessage(data.error));
    return;
  }

  showTransition(data.user?.name);
}

document.addEventListener("DOMContentLoaded", () => {
  const loginForm = $("loginForm");
  const registerForm = $("registerForm");
  const toLandingBtn = $("loginToLandingBtn");

  if (loginForm) loginForm.addEventListener("submit", handleLoginSubmit);
  if (registerForm) registerForm.addEventListener("submit", handleRegisterSubmit);

  if (toLandingBtn) {
    toLandingBtn.addEventListener("click", () => {
      window.location.href = "/landing";
    });
  }
});

