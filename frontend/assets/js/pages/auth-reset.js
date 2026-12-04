import { authApi, errorMessage } from "../api.js";
import { mountAuthStory } from "../auth-shell.js";
import {
  clearFieldErrors,
  hydrateIcons,
  icon,
  queryParam,
  setBusy,
  setFieldError,
  showAlert,
  wirePasswordToggle,
} from "../ui.js";
import { validateReset } from "../validation.js";

mountAuthStory({
  highlight: "next move.",
  text: "Choose a new password. The link you followed can only be used once.",
});

hydrateIcons();

document.querySelectorAll("[data-password-toggle]").forEach(wirePasswordToggle);

const token = queryParam("token");
const form = document.querySelector("[data-reset-form]");
const alertSlot = document.querySelector("[data-alert]");
const card = document.querySelector("[data-card]");

function showStatus({ kind, title, text, action }) {
  card.innerHTML = `
    <div class="auth-status${kind === "error" ? " auth-status--error" : ""}">
      <span class="auth-status__icon">${icon(kind === "error" ? "close" : "check")}</span>
      <h2>${title}</h2>
      <p>${text}</p>
      <a class="btn ${kind === "error" ? "btn--ghost" : "btn--brand"} btn--block" href="${action.href}">
        ${action.label}
      </a>
    </div>
  `;
}

if (!token) {
  showStatus({
    kind: "error",
    title: "This link is incomplete",
    text: "Open the reset link from your email again, or request a new one.",
    action: { href: "forgot-password.html", label: "Request a new link" },
  });
} else {
  form.hidden = false;

  form.addEventListener("submit", async (event) => {
    event.preventDefault();

    clearFieldErrors(form);
    showAlert(alertSlot, "");

    const data = {
      password: form.password.value,
      confirmPassword: form.confirm_password.value,
    };

    const errors = validateReset(data);

    if (Object.keys(errors).length) {
      Object.entries(errors).forEach(([field, message]) =>
        setFieldError(form, field, message),
      );

      return;
    }

    const button = form.querySelector('button[type="submit"]');

    setBusy(button, true, "Updating...");

    try {
      const result = await authApi.resetPassword(
        token,
        data.password,
        data.confirmPassword,
      );

      showStatus({
        kind: "success",
        title: "Password updated",
        text: result.message,
        action: { href: "login.html", label: "Log in with your new password" },
      });
    } catch (error) {
      if (error.status === 400) {
        showStatus({
          kind: "error",
          title: "This link cannot be used",
          text: errorMessage(error),
          action: { href: "forgot-password.html", label: "Request a new link" },
        });
      } else if (error.status === 422) {
        showAlert(alertSlot, errorMessage(error), "error");
      } else {
        showAlert(alertSlot, errorMessage(error), "error");
      }
    } finally {
      setBusy(button, false);
    }
  });
}
