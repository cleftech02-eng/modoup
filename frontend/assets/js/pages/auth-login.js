import { errorMessage } from "../api.js";
import { mountAuthStory, redirectIfSignedIn, safeNext } from "../auth-shell.js";
import { login } from "../auth.js";
import { mountGoogleButton } from "../google.js";
import {
  GOOGLE_MARK,
  clearFieldErrors,
  hydrateIcons,
  setBusy,
  setFieldError,
  showAlert,
  wirePasswordToggle,
} from "../ui.js";
import { isEmail } from "../validation.js";

mountAuthStory({
  highlight: "next move.",
  text: "Welcome back. Pick up where you left off and keep climbing.",
});

hydrateIcons();

document.querySelectorAll("[data-password-toggle]").forEach(wirePasswordToggle);

const form = document.querySelector("[data-login-form]");
const alertSlot = document.querySelector("[data-alert]");
const googleSlot = document.querySelector("[data-google-slot]");
const rememberInput = form.querySelector('input[name="remember"]');
const params = new URLSearchParams(window.location.search);

if (params.get("signedOut")) {
  showAlert(alertSlot, "You have been signed out.", "success");
} else if (params.get("deleted")) {
  showAlert(alertSlot, "Your account has been deleted.", "success");
} else if (params.get("expired")) {
  showAlert(alertSlot, "Your session expired. Please log in again.", "info");
}

if (params.get("email")) {
  if (form.identifier) form.identifier.value = params.get("email");
}

if (googleSlot) googleSlot.innerHTML = `<span data-google-placeholder>${GOOGLE_MARK}</span>`;

redirectIfSignedIn().then((signedIn) => {
  if (signedIn || !googleSlot) return;

  mountGoogleButton({
    slot: googleSlot,
    remember: Boolean(rememberInput && rememberInput.checked),
    onSignedIn: () => window.location.replace(safeNext()),
    onError: (error) => showAlert(alertSlot, errorMessage(error), "error"),
  });
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();

  clearFieldErrors(form);
  showAlert(alertSlot, "");

  const identifier = form.identifier.value.trim();
  const password = form.password.value;

  let invalid = false;

  if (!identifier) {
    setFieldError(form, "identifier", "Enter your username or email.");
    invalid = true;
  }

  if (!password) {
    setFieldError(form, "password", "Enter your password.");
    invalid = true;
  }

  if (invalid) return;

  const button = form.querySelector('button[type="submit"]');

  setBusy(button, true, "Logging in...");

  try {
    await login(identifier, password, rememberInput.checked);
    window.location.replace(safeNext());
  } catch (error) {
    if (error.status === 401) {
      showAlert(alertSlot, "Incorrect username or password.", "error");
    } else if (error.status === 429) {
      showAlert(
        alertSlot,
        "Too many failed attempts. Please wait before trying again.",
        "error",
      );
    } else {
      showAlert(alertSlot, errorMessage(error), "error");
    }
  } finally {
    setBusy(button, false);
  }
});
