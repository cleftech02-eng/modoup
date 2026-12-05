import { errorMessage } from "../api.js";
import { mountAuthStory } from "../auth-shell.js";
import { authApi } from "../api.js";
import {
  clearFieldErrors,
  hydrateIcons,
  setBusy,
  setFieldError,
  showAlert,
  wirePasswordToggle,
} from "../ui.js";
import { validateReset } from "../validation.js";

mountAuthStory({
  highlight: "next move.",
  text: "Set a new password and get back to learning.",
});

hydrateIcons();

document.querySelectorAll("[data-password-toggle]").forEach(wirePasswordToggle);

const form = document.querySelector("[data-reset-form]");
const alertSlot = document.querySelector("[data-alert]");
const tokenInput = form.querySelector('input[name="token"]');

const params = new URLSearchParams(window.location.search);

if (params.get("token")) tokenInput.value = params.get("token");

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

  const token = tokenInput.value.trim();

  if (!token) {
    showAlert(alertSlot, "Missing or invalid reset token.", "error");
    return;
  }

  const button = form.querySelector('button[type="submit"]');

  setBusy(button, true, "Updating...");

  try {
    await authApi.confirmEmailReset({
      token,
      new_password: data.password,
      confirm_password: data.confirmPassword,
    });

    showAlert(alertSlot, "Password updated. You can now log in.", "success");

    setTimeout(() => {
      window.location.replace("login.html");
    }, 1200);
  } catch (error) {
    showAlert(alertSlot, errorMessage(error) || "Invalid or expired reset token.", "error");
  } finally {
    setBusy(button, false);
  }
});
