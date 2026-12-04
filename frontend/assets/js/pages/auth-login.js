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

if (params.get("email")) form.email.value = params.get("email");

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

function showUnverifiedHelp(email) {
  showAlert(
    alertSlot,
    "This account still needs email verification. Open the link we emailed you, or request a new one.",
    "info",
  );

  const help = document.querySelector("[data-unverified]");

  if (help) {
    help.hidden = false;
    help.querySelector("a").href = `verify-email.html?email=${encodeURIComponent(email)}`;
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();

  clearFieldErrors(form);
  showAlert(alertSlot, "");

  const email = form.email.value.trim();
  const password = form.password.value;

  let invalid = false;

  if (!isEmail(email)) {
    setFieldError(form, "email", "Enter a valid email address.");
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
    await login(email, password, rememberInput.checked);
    window.location.replace(safeNext());
  } catch (error) {
    if (error.status === 401) {
      showAlert(alertSlot, "Incorrect email or password.", "error");
    } else if (error.status === 403) {
      showUnverifiedHelp(email);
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
