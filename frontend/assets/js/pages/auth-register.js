import { errorMessage } from "../api.js";
import { mountAuthStory, redirectIfSignedIn } from "../auth-shell.js";
import { signup } from "../auth.js";
import { mountGoogleButton } from "../google.js";
import { mountResendPanel } from "../resend.js";
import {
  GOOGLE_MARK,
  clearFieldErrors,
  hydrateIcons,
  icon,
  setBusy,
  setFieldError,
  showAlert,
  wirePasswordToggle,
} from "../ui.js";
import { validateRegistration } from "../validation.js";

mountAuthStory({
  highlight: "next move.",
  text: "Learn new skills. Build with others, level up together.",
});

hydrateIcons();

document.querySelectorAll("[data-password-toggle]").forEach(wirePasswordToggle);

const form = document.querySelector("[data-register-form]");
const alertSlot = document.querySelector("[data-alert]");
const successPanel = document.querySelector("[data-success]");
const resendSlot = document.querySelector("[data-resend]");
const googleSlot = document.querySelector("[data-google-slot]");
const rememberInput = form.querySelector('input[name="remember"]');

if (googleSlot) googleSlot.innerHTML = `<span data-google-placeholder>${GOOGLE_MARK}</span>`;

redirectIfSignedIn().then((signedIn) => {
  if (signedIn || !googleSlot) return;

  mountGoogleButton({
    slot: googleSlot,
    remember: Boolean(rememberInput && rememberInput.checked),
    onSignedIn: () => window.location.replace("dashboard.html"),
    onError: (error) => showAlert(alertSlot, errorMessage(error), "error"),
  });
});

function showSuccess({ email, emailSent }) {
  form.hidden = true;
  successPanel.hidden = false;

  successPanel.innerHTML = `
    <div class="auth-status">
      <span class="auth-status__icon">${icon("mail")}</span>
      <h2>${emailSent ? "Check your inbox" : "Account created"}</h2>
      <p>
        ${
          emailSent
            ? `We sent a verification link to <strong>${email}</strong>. Open it to activate your account, then log in.`
            : `Your account for <strong>${email}</strong> is ready, but the verification email could not be sent. Use the button below to try again.`
        }
      </p>
      <a class="btn btn--ghost btn--block" href="login.html">Go to log in</a>
    </div>
    <div data-resend></div>
  `;

  mountResendPanel({
    container: successPanel.querySelector("[data-resend]"),
    email,
  });
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();

  clearFieldErrors(form);
  showAlert(alertSlot, "");

  const data = {
    fullName: form.full_name.value,
    email: form.email.value,
    password: form.password.value,
    confirmPassword: form.confirm_password.value,
  };

  const errors = validateRegistration(data);

  if (Object.keys(errors).length) {
    Object.entries(errors).forEach(([field, message]) =>
      setFieldError(form, field, message),
    );

    const firstInvalid = form.querySelector(`[name="${Object.keys(errors)[0]}"]`);

    if (firstInvalid) firstInvalid.focus();

    return;
  }

  const button = form.querySelector('button[type="submit"]');

  setBusy(button, true, "Creating account...");

  try {
    // Registration does not sign the user in: the backend requires a verified
    // email before login, so the UI never fakes a session here.
    const result = await signup(data.fullName, data.email, data.password);

    showSuccess({
      email: data.email.trim().toLowerCase(),
      emailSent: result.email_sent,
    });
  } catch (error) {
    if (error.status === 400) {
      const message = errorMessage(error);

      if (/registered|exists/i.test(message)) {
        setFieldError(form, "email", "That email is already registered. Try logging in.");
      } else {
        showAlert(alertSlot, message, "error");
      }
    } else if (error.status === 422) {
      showAlert(alertSlot, errorMessage(error), "error");
    } else if (error.status === 429) {
      showAlert(alertSlot, "Too many attempts. Please wait a moment and try again.", "error");
    } else {
      showAlert(alertSlot, errorMessage(error), "error");
    }
  } finally {
    setBusy(button, false);
  }
});
