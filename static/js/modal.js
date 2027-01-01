// Reusable modal: loads a server-rendered form into a <dialog> and submits it.
(function () {
  const modal = document.getElementById("modal");
  if (!modal || !modal.showModal) return;
  const headers = { "X-Modal": "1" };
  let pressedOutside = false;

  function show(html) {
    modal.innerHTML = html;
    if (!modal.open) modal.showModal();
    const field = modal.querySelector("input:not([type=hidden]), select, textarea");
    if (field) field.focus();
  }

  // A redirect followed by fetch means the session ended: go to that page.
  async function request(url, options) {
    const response = await fetch(url, { ...options, headers });
    if (response.redirected) {
      window.location.assign(response.url);
      return null;
    }
    return response;
  }

  // Order lines: copy the empty form and count it in the management form.
  document.addEventListener("click", (event) => {
    const button = event.target.closest("[data-formset-add]");
    if (!button) return;
    const formset = button.closest("[data-formset]");
    const total = formset.querySelector("[name$=-TOTAL_FORMS]");
    const html = formset.querySelector("[data-formset-empty]").innerHTML.replaceAll("__prefix__", total.value);
    formset.querySelector("[data-formset-rows]").insertAdjacentHTML("beforeend", html);
    total.value = Number(total.value) + 1;
  });

  document.addEventListener("click", async (event) => {
    const opener = event.target.closest("[data-modal]");
    if (opener) {
      event.preventDefault();
      opener.closest("details")?.removeAttribute("open");
      const response = await request(opener.href);
      if (response?.ok) show(await response.text());
      else if (response) window.location.assign(opener.href);
      return;
    }
    if (modal.open && event.target.closest("[data-modal-close]")) {
      event.preventDefault();
      modal.close();
    }
    // Close the row menus when the click lands elsewhere.
    document.querySelectorAll("details.kebab-wrap[open]").forEach((menu) => {
      if (!menu.contains(event.target)) menu.removeAttribute("open");
    });
  });

  // Row menus are placed in the viewport, so a scrolling table cannot clip them.
  document.addEventListener("toggle", (event) => {
    const wrap = event.target;
    if (!wrap.matches?.("details.kebab-wrap") || !wrap.open) return;
    const button = wrap.querySelector("summary").getBoundingClientRect();
    const menu = wrap.querySelector(".kebab-menu");
    const below = window.innerHeight - button.bottom > menu.offsetHeight + 8;
    menu.style.top = `${below ? button.bottom + 4 : button.top - menu.offsetHeight - 4}px`;
    menu.style.left = `${Math.max(8, button.right - menu.offsetWidth)}px`;
  }, true);
  window.addEventListener("scroll", () => {
    document.querySelectorAll("details.kebab-wrap[open]").forEach((menu) => menu.removeAttribute("open"));
  }, true);

  modal.addEventListener("mousedown", (event) => { pressedOutside = event.target === modal; });
  modal.addEventListener("click", (event) => {
    if (pressedOutside && event.target === modal) modal.close();
  });
  modal.addEventListener("close", () => { modal.innerHTML = ""; });

  modal.addEventListener("submit", async (event) => {
    event.preventDefault();
    const form = event.target;
    const button = form.querySelector("[type=submit]");
    const label = button.textContent;
    button.textContent = button.dataset.busyLabel || label;
    button.disabled = true;
    try {
      const response = await request(form.action, { method: "POST", body: new FormData(form) });
      if (!response) return;
      const target = response.headers.get("X-Redirect");
      if (response.status === 204 && target) {
        // Reload in place to keep the search and the page number.
        if (new URL(target, window.location.href).pathname === window.location.pathname) window.location.reload();
        else window.location.assign(target);
      } else if (response.ok) {
        show(await response.text());
      } else {
        window.location.reload();
      }
    } catch {
      button.textContent = label;
      button.disabled = false;
    }
  });
})();
