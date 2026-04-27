// Footer year
document.getElementById("year").textContent = new Date().getFullYear();

// Replace header "Login" with actual logged in user and menu details.
(async () => {
  const nameEl = document.getElementById("userName");
  const initialEl = document.getElementById("userInitial");
  const menuNameEl = document.getElementById("userMenuName");
  const menuAvatarEl = document.getElementById("userMenuAvatar");
  const menuEmailEl = document.getElementById("userMenuEmail");

  if (!nameEl || !initialEl) return;

  try {
    const res = await fetch("/api/me", { headers: { Accept: "application/json" } });
    if (!res.ok) return;
    const data = await res.json();
    if (!data?.ok || !data?.user?.name) return;

    const name = String(data.user.name);
    const initial = name.trim().slice(0, 1).toUpperCase() || "A";

    nameEl.textContent = name;
    initialEl.textContent = initial;

    if (menuNameEl) menuNameEl.textContent = name;
    if (menuAvatarEl) menuAvatarEl.textContent = initial;
    if (menuEmailEl && data.user.email) menuEmailEl.textContent = data.user.email;
  } catch {
    // ignore
  }
})();

const overlay = document.getElementById("overlay");
const categoryMenu = document.getElementById("categoryMenu");
const categoryClose = document.getElementById("categoryClose");
const menuToggleMobile = document.getElementById("menuToggleMobile");

const searchToggle = document.getElementById("searchToggle");
const searchPanel = document.getElementById("searchPanel");
const searchClose = document.getElementById("searchClose");

const userBadge = document.getElementById("userBadge");
const userMenu = document.getElementById("userMenu");

function openMenu() {
  categoryMenu.classList.add("open");
  overlay.classList.add("open");
}

function closeMenu() {
  categoryMenu.classList.remove("open");
  overlay.classList.remove("open");
}

function openSearch() {
  searchPanel.classList.add("open");
  overlay.classList.add("open");
  const input = searchPanel.querySelector("input");
  if (input) {
    setTimeout(() => input.focus(), 150);
  }
}

function closeSearch() {
  searchPanel.classList.remove("open");
  overlay.classList.remove("open");
}

function openUserMenu() {
  if (userMenu) {
    userMenu.classList.add("open");
  }
}

function closeUserMenu() {
  if (userMenu) {
    userMenu.classList.remove("open");
  }
}

if (menuToggleMobile) {
  menuToggleMobile.addEventListener("click", () => {
    const isOpen = categoryMenu.classList.contains("open");
    if (isOpen) {
      closeMenu();
    } else {
      closeSearch();
      closeUserMenu();
      openMenu();
    }
  });
}

if (categoryClose) {
  categoryClose.addEventListener("click", () => {
    closeMenu();
  });
}

if (searchToggle) {
  searchToggle.addEventListener("click", () => {
    const isOpen = searchPanel.classList.contains("open");
    if (isOpen) {
      closeSearch();
    } else {
      closeMenu();
      closeUserMenu();
      openSearch();
    }
  });
}

if (searchClose) {
  searchClose.addEventListener("click", () => {
    closeSearch();
  });
}

if (overlay) {
  overlay.addEventListener("click", () => {
    closeMenu();
    closeSearch();
    closeUserMenu();
  });
}

if (userBadge && userMenu) {
  userBadge.addEventListener("click", (e) => {
    e.stopPropagation();
    const isOpen = userMenu.classList.contains("open");
    if (isOpen) {
      closeUserMenu();
    } else {
      closeMenu();
      closeSearch();
      openUserMenu();
    }
  });
}

document.addEventListener("click", (e) => {
  if (!userMenu || !userBadge) return;
  if (!userMenu.contains(e.target) && !userBadge.contains(e.target)) {
    closeUserMenu();
  }
});

document.addEventListener("keydown", (e) => {
  if (e.key === "Escape") {
    closeMenu();
    closeSearch();
    closeUserMenu();
  }
});

// User menu item actions
const userMenuButtons = document.querySelectorAll(".user-menu-item");
userMenuButtons.forEach((btn) => {
  btn.addEventListener("click", async () => {
    const action = btn.dataset.action;
    if (action === "signout") {
      try {
        await fetch("/api/logout", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: "{}",
        });
      } catch {
        // ignore
      }
      window.location.href = "/";
      return;
    }

    const routes = {
      tickets: "/mytickets",
      history: "/booking-history",
      payments: "/wallet",
      notifications: "/notifications",
      settings: "/account",
      preferences: "/preferences",
      support: "/support",
      "quick-book": "/experience",
      watchlist: "/watchlist",
      calendar: "/calendar",
      loyalty: "/loyalty",
    };

    const target = routes[action];
    closeUserMenu();
    if (target) {
      window.location.href = target;
    }
  });
});

