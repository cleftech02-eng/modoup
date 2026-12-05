import { errorMessage } from "../api.js";
import { mountAuthStory, redirectIfSignedIn } from "../auth-shell.js";
import { authApi } from "../api.js";
import {
  clearFieldErrors,
  hydrateIcons,
  setBusy,
  setFieldError,
  showAlert,
  wirePasswordToggle,
} from "../ui.js";
import { passwordProblems } from "../validation.js";

mountAuthStory({
  highlight: "next move.",
  text: "Recover access and get back to learning.",
});

hydrateIcons();

document.querySelectorAll("[data-password-toggle]").forEach(wirePasswordToggle);

const form = document.querySelector("[data-recovery-form]");
const alertSlot = document.querySelector("[data-alert]");

redirectIfSignedIn().then((signedIn) => {
  if (signedIn) window.location.replace("dashboard.html");
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();

  clearFieldErrors(form);
  showAlert(alertSlot, "");

  const email = (form.identifier && form.identifier.value || "").trim();

  if (!email) {
    setFieldError(form, "identifier", "Enter your email address.");
    return;
  }

  const button = form.querySelector('button[type="submit"]');

  setBusy(button, true, "Sending...");

  try {
    const result = await authApi.requestEmailReset({ identifier: email });
    showAlert(alertSlot, (result && result.message) || "If the account exists, a reset link has been sent.", "info");
  } catch (error) {
    if (error && error.status === 429) {
      showAlert(alertSlot, "Too many password reset requests. Please try again later.", "error");
    } else {
      showAlert(alertSlot, errorMessage(error) || "Could not request a reset link.", "error");
    }
  } finally {
    setBusy(button, false);
  }
});

const emailButton = document.querySelector("[data-email-request]");

if (emailButton) {
  emailButton.addEventListener("click", async () => {
    const input = document.querySelector("[data-email-input]");
    const identifier = (input && input.value.trim()) || "";

    if (!identifier) {
      showAlert(alertSlot, "Enter an email address.", "error");
      return;
    }

    setBusy(emailButton, true, "Sending...");

    try {
      const result = await authApi.requestEmailReset({ identifier });

      showAlert(alertSlot, (result && result.message) || "If the account exists, a reset link has been sent.", "info");
    } catch (error) {
      showAlert(alertSlot, errorMessage(error) || "Could not request a reset link.", "error");
    } finally {
      setBusy(emailButton, false);
    }
  });
}
