import { errorMessage } from "../api.js";
import { mountAuthStory, redirectIfSignedIn } from "../auth-shell.js";
import { authApi } from "../api.js";
import {
  clearFieldErrors,
  hydrateIcons,
  setBusy,
  setFieldError,
  showAlert,
} from "../ui.js";

mountAuthStory({
  highlight: "next move.",
  text: "Enter your email and we will send a secure link to reset your password.",
});

hydrateIcons();

const form = document.querySelector("[data-recovery-form]");
const alertSlot = document.querySelector("[data-alert]");

redirectIfSignedIn().then((signedIn) => {
  if (signedIn) window.location.replace("dashboard.html");
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();

  clearFieldErrors(form);
  showAlert(alertSlot, "");

  const email = (form.email && form.email.value ? form.email.value : "").trim();

  if (!email) {
    setFieldError(form, "email", "Enter your email address.");
    return;
  }

  const button = form.querySelector('button[type="submit"]');

  setBusy(button, true, "Sending...");

  try {
    const result = await authApi.requestEmailReset({ identifier: email });
    showAlert(
      alertSlot,
      (result && result.message) || "If an account exists, a reset link has been sent.",
      "info",
    );
  } catch (error) {
    if (error && error.status === 429) {
      showAlert(alertSlot, errorMessage(error), "error");
    } else {
      showAlert(
        alertSlot,
        errorMessage(error) || "Could not request a reset link.",
        "error",
      );
    }
  } finally {
    setBusy(button, false);
  }
});
