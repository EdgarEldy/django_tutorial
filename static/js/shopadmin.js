// Theme toggle of the ShopAdmin layout.
(function () {
  const root = document.documentElement;
  const toggle = document.getElementById("theme-toggle");
  if (!toggle) return;
  toggle.addEventListener("click", () => {
    const dark = root.dataset.theme
      ? root.dataset.theme === "dark"
      : window.matchMedia("(prefers-color-scheme: dark)").matches;
    root.dataset.theme = dark ? "light" : "dark";
    localStorage.setItem("theme", root.dataset.theme);
  });
})();

// Tell the server the time zone, so that dates are shown in local time.
(function () {
  const zone = Intl.DateTimeFormat().resolvedOptions().timeZone;
  if (zone) document.cookie = `timezone=${encodeURIComponent(zone)}; path=/; max-age=31536000; SameSite=Lax`;
})();

// Show or hide the content of a password field.
(function () {
  const { showLabel = "Show", hideLabel = "Hide" } = document.body.dataset;
  document.querySelectorAll("input[type=password]").forEach((input) => {
    const field = document.createElement("div");
    field.className = "password-field";
    input.replaceWith(field);

    const button = document.createElement("button");
    button.type = "button";
    button.className = "password-toggle";
    button.textContent = showLabel;
    button.setAttribute("aria-pressed", "false");
    button.addEventListener("click", () => {
      const hidden = input.type === "password";
      input.type = hidden ? "text" : "password";
      button.textContent = hidden ? hideLabel : showLabel;
      button.setAttribute("aria-pressed", String(hidden));
    });
    field.append(input, button);
  });
})();
