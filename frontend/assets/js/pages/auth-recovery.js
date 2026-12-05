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

  const data = {
    identifier: form.identifier.value,
    recovery_code: form.recovery_code.value,
    new_password: form.new_password.value,
    confirm_password: form.confirm_password.value,
  };

  const errors = {};

  if (!data.identifier.trim()) {
    errors.identifier = "Enter your username or email.";
  }

  if (!data.recovery_code.trim()) {
    errors.recovery_code = "Enter your recovery code.";
  }

  const problems = passwordProblems(data.new_password);

  if (problems.length) errors.new_password = problems.join(" ");

  if (data.new_password !== data.confirm_password) {
    errors.confirm_password = "The passwords do not match.";
  }

  if (Object.keys(errors).length) {
    Object.entries(errors).forEach(([field, message]) =>
      setFieldError(form, field, message),
    );

    return;
  }

  const button = form.querySelector('button[type="submit"]');

  setBusy(button, true, "Resetting...");

  try {
    await authApi.recoveryReset({
      identifier: data.identifier.trim(),
      recovery_code: data.recovery_code.trim(),
      new_password: data.new_password,
      confirm_password: data.confirm_password,
    });

    showAlert(alertSlot, "Password updated. You can now log in.", "success");

    setTimeout(() => {
      window.location.replace("login.html");
    }, 1200);
  } catch (error) {
    if (error.status === 429) {
      showAlert(alertSlot, "Too many attempts. Please wait before trying again.", "error");
    } else {
      showAlert(alertSlot, errorMessage(error) || "Invalid recovery code or account.", "error");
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
