const html = document.documentElement;
const themes = ["system", "light", "dark"];

function syncThemeButton() {
  const button = document.querySelector(".theme-toggle");
  if (!button) return;
  const current = html.dataset.theme ?? "system";
  const label = button.getAttribute(`data-label-${current}`);
  if (label) {
    button.setAttribute("aria-label", label);
    button.setAttribute("title", label);
  }
}

try {
  const saved = localStorage.getItem("theme");
  if (saved === "dark" || saved === "light") {
    html.dataset.theme = saved;
  }
} catch {}

document.addEventListener("DOMContentLoaded", syncThemeButton);

function applyTheme(theme) {
  if (theme === "system") {
    delete html.dataset.theme;
  } else {
    html.dataset.theme = theme;
  }
  syncThemeButton();
  try {
    localStorage.setItem("theme", theme);
  } catch {}
}

document.addEventListener("click", (event) => {
  if (!event.target.closest(".theme-toggle")) return;
  const next = themes[(themes.indexOf(html.dataset.theme ?? "system") + 1) % themes.length];
  if (document.startViewTransition) {
    document.startViewTransition(() => applyTheme(next));
  } else {
    applyTheme(next);
  }
});

matchMedia("(width > 768px)").addEventListener("change", (event) => {
  if (event.matches) document.getElementById("site-nav")?.hidePopover?.();
});
