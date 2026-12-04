import { authApi, errorMessage } from "../api.js";
import { mountAuthStory, redirectIfSignedIn } from "../auth-shell.js";
import {
  clearFieldErrors,
  escapeHtml,
  hydrateIcons,
  setBusy,
  setFieldError,
  showAlert,
} from "../ui.js";
import { isEmail } from "../validation.js";

mountAuthStory({
  highlight: "next move.",
  text: "Forgot your password? We will email you a secure link to choose a new one.",
});

hydrateIcons();
redirectIfSignedIn();

const form = document.querySelector("[data-forgot-form]");
const alertSlot = document.querySelector("[data-alert]");
const formWrap = document.querySelector("[data-form-wrap]");
const sent = document.querySelector("[data-sent]");
const sentText = document.querySelector("[data-sent-text]");
const sentQuota = document.querySelector("[data-sent-quota]");
const resendButton = document.querySelector("[data-resend]");

let cooldownTimer = null;
let coolingUntil = 0;

function startCooldown(seconds) {
  clearInterval(cooldownTimer);

  let remaining = Math.max(0, Math.round(seconds));

  coolingUntil = Date.now() + remaining * 1000;

  const paint = () => {
    if (remaining <= 0) {
      clearInterval(cooldownTimer);
      coolingUntil = 0;
      resendButton.disabled = false;

      return;
    }

    resendButton.disabled = true;
    sentQuota.hidden = false;
    sentQuota.textContent = `You can resend in ${remaining}s. Each address can receive up to 3 reset emails per hour.`;
    remaining -= 1;
  };

  paint();
  cooldownTimer = setInterval(paint, 1000);
}

function showSent(email) {
  formWrap.hidden = true;
  sent.hidden = false;
  sentText.innerHTML = `If <strong>${escapeHtml(email)}</strong> belongs to a MODO UP account, a reset link is on its way. The link expires in 1 hour.`;
  sentQuota.textContent =
    "Didn't get it? Check your spam folder, then resend. Each address can receive up to 3 reset emails per hour.";
  sentQuota.hidden = false;
  startCooldown(60);
}

async function requestLink(email, { initial = false } = {}) {
  try {
    if (initial) {
      await authApi.forgotPassword(email);
      showSent(email);
    } else {
      setBusy(resendButton, true, "Sending...");
      await authApi.forgotPassword(email);
      sentQuota.hidden = false;
      sentQuota.textContent = "A new reset link has been sent.";
      startCooldown(60);
    }
  } catch (error) {
    if (error.status === 429) {
      const retryAfter =
        (error.payload &&
          error.payload.detail &&
          error.payload.detail.retry_after_seconds) ||
        60;

      if (!sent.hidden) {
        startCooldown(retryAfter);
      } else {
        showAlert(
          alertSlot,
          "Too many reset requests for this address. Please try again later.",
          "error",
        );
      }
    } else if (!sent.hidden) {
      sentQuota.hidden = false;
      sentQuota.textContent = errorMessage(error);
    } else {
      showAlert(alertSlot, errorMessage(error), "error");
    }
  } finally {
    setBusy(resendButton, false);

    // setBusy re-enables the button; keep it locked while the cooldown runs.
    if (Date.now() < coolingUntil) resendButton.disabled = true;
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();

  clearFieldErrors(form);
  showAlert(alertSlot, "");

  const email = form.email.value.trim();

  if (!isEmail(email)) {
    setFieldError(form, "email", "Enter the email address on your account.");

    return;
  }

  const button = form.querySelector('button[type="submit"]');

  setBusy(button, true, "Sending...");

  try {
    await requestLink(email, { initial: true });
  } finally {
    setBusy(button, false);
  }
});

resendButton.addEventListener("click", () => {
  const email = form.email.value.trim();

  requestLink(email, { initial: false });
});
