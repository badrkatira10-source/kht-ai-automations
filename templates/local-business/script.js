/* Local Business template — vanilla JS, no dependencies.
 * 1. Edit CONFIG below (business data + where the form is sent).
 * 2. That is all: texts marked with data-config are filled automatically.
 */
(() => {
  "use strict";

  const CONFIG = {
    businessName: "Your Business",
    address: "Street 123, Your City",
    phone: "+00 000 000 000",
    email: "hello@example.com",
    // Where the form is sent (POST, JSON). Works with Formspree, Netlify Forms
    // alternatives, your own API, a Zapier/Make webhook, etc.
    // Leave empty to fall back to opening the visitor's email app (mailto).
    formEndpoint: "",
  };

  // ---- Fill business data ------------------------------------------------
  document.querySelectorAll("[data-config]").forEach((el) => {
    const value = CONFIG[el.dataset.config];
    if (value) el.textContent = value;
  });
  document.querySelectorAll("[data-config-href]").forEach((el) => {
    const key = el.dataset.configHref;
    if (key === "phone") el.href = "tel:" + CONFIG.phone.replace(/[^\d+]/g, "");
    if (key === "email") el.href = "mailto:" + CONFIG.email;
  });
  document.getElementById("year").textContent = new Date().getFullYear();
  if (CONFIG.businessName !== "Your Business") document.title = CONFIG.businessName;

  // ---- Mobile menu -------------------------------------------------------
  const toggle = document.querySelector(".nav-toggle");
  const nav = document.getElementById("nav");
  const setMenu = (open) => {
    nav.classList.toggle("is-open", open);
    toggle.setAttribute("aria-expanded", String(open));
    toggle.setAttribute("aria-label", open ? "Close menu" : "Open menu");
  };
  toggle.addEventListener("click", () => setMenu(toggle.getAttribute("aria-expanded") !== "true"));
  nav.addEventListener("click", (e) => { if (e.target.closest("a")) setMenu(false); });
  document.addEventListener("keydown", (e) => { if (e.key === "Escape") setMenu(false); });

  // ---- Contact form ------------------------------------------------------
  const form = document.getElementById("contact-form");
  const status = document.getElementById("form-status");
  const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;

  const setError = (field, message) => {
    const input = form.elements[field];
    document.getElementById(field + "-error").textContent = message;
    input.setAttribute("aria-invalid", message ? "true" : "false");
  };

  /** Returns true when the form is valid; shows inline errors otherwise. */
  const validate = () => {
    const f = form.elements;
    const checks = {
      name: f.name.value.trim().length >= 2 ? "" : "Please enter your name.",
      email: EMAIL_RE.test(f.email.value.trim()) ? "" : "Please enter a valid email.",
      message: f.message.value.trim().length >= 10 ? "" : "Please write at least 10 characters.",
      consent: f.consent.checked ? "" : "You must accept to continue.",
    };
    Object.entries(checks).forEach(([field, msg]) => setError(field, msg));
    return Object.values(checks).every((msg) => msg === "");
  };

  const showStatus = (text, kind) => {
    status.textContent = text;
    status.className = "form__status " + kind;
  };

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    showStatus("", "");
    if (!validate()) return;
    if (form.elements.website.value) return; // honeypot filled -> silently drop bots

    const data = {
      name: form.elements.name.value.trim(),
      email: form.elements.email.value.trim(),
      phone: form.elements.phone.value.trim(),
      message: form.elements.message.value.trim(),
      source: "contact form",
    };

    // No endpoint configured: open the visitor's email app as a graceful fallback.
    if (!CONFIG.formEndpoint) {
      const body = `${data.message}\n\n${data.name} · ${data.phone}\n${data.email}`;
      window.location.href = `mailto:${CONFIG.email}?subject=${encodeURIComponent("Website enquiry from " + data.name)}&body=${encodeURIComponent(body)}`;
      showStatus("Opening your email app…", "is-ok");
      return;
    }

    const button = form.querySelector("button[type=submit]");
    button.disabled = true;
    try {
      const res = await fetch(CONFIG.formEndpoint, {
        method: "POST",
        headers: { "Content-Type": "application/json", Accept: "application/json" },
        body: JSON.stringify(data),
      });
      if (!res.ok) throw new Error("HTTP " + res.status);
      form.reset();
      showStatus("Thank you! We will reply as soon as possible.", "is-ok");
    } catch (err) {
      showStatus("Something went wrong. Please try again or contact us by phone.", "is-error");
    } finally {
      button.disabled = false;
    }
  });
})();
