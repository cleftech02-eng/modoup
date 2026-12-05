import { errorMessage } from "../api.js";
import { mountAuthStory, redirectIfSignedIn } from "../auth-shell.js";
import { signup } from "../auth.js";
import { mountGoogleButton } from "../google.js";
import {
  GOOGLE_MARK,
  clearFieldErrors,
  escapeHtml,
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

function showSuccess({ email, recoveryCode }) {
  form.hidden = true;
  successPanel.hidden = false;

  const emailLine = email
    ? `Your account for <strong>${escapeHtml(email)}</strong> is ready.`
    : "Your account is ready.";

  const recoveryBlock = recoveryCode
    ? `
      <div class="auth-status__code">
        <p class="auth-note" style="text-align:left">
          Save this recovery code somewhere safe. It is shown only once and is
          the only way to reset your password without an email.
        </p>
        <div class="auth-field" style="margin:.6rem 0">
          <input type="text" readonly value="${escapeHtml(recoveryCode)}" />
        </div>
        <button class="btn btn--ghost btn--block" type="button" data-copy-code>Copy code</button>
      </div>
    `
    : "";

  successPanel.innerHTML = `
    <div class="auth-status">
      <span class="auth-status__icon">${icon("check")}</span>
      <h2>Account created</h2>
      <p>${emailLine} You can now log in.</p>
      ${recoveryBlock}
      <a class="btn btn--brand btn--block" href="login.html">Go to log in</a>
    </div>
  `;

  const copyButton = successPanel.querySelector("[data-copy-code]");

  if (copyButton) {
    copyButton.addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText(recoveryCode);
        copyButton.textContent = "Copied";
      } catch {
        copyButton.textContent = "Copy failed";
      }
    });
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();

  clearFieldErrors(form);
  showAlert(alertSlot, "");

  const data = {
    fullName: form.full_name.value,
    username: form.username.value,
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
    const result = await signup({
      fullName: data.fullName,
      username: data.username,
      email: data.email,
      password: data.password,
    });

    showSuccess({
      email: (data.email || "").trim().toLowerCase(),
      recoveryCode: result && result.recovery_code,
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
