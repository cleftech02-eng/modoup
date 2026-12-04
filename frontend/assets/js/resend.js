/**
 * Verification resend panel.
 *
 * The backend is the only authority on the five-send limit; this component
 * simply renders what it reports. Nothing is stored in the browser, so a
 * refresh cannot reset the count.
 */

import { authApi, errorMessage } from "./api.js";
import { icon, setBusy } from "./ui.js";

let countdownTimer = null;

export function mountResendPanel({ container, email = "", onChange }) {
  if (!container) return;

  container.innerHTML = `
    <form class="resend-form" novalidate>
      <div class="auth-field">
        <span class="auth-field__icon">${icon("mail")}</span>
        <label class="sr-only" for="resend-email">Email address</label>
        <input id="resend-email" name="email" type="email" autocomplete="email"
               placeholder="Email Address" value="${email}" required>
      </div>
      <div class="auth-error" data-error="email" role="alert"></div>
      <button class="btn btn--brand btn--block" type="submit">Resend verification email</button>
      <p class="auth-progress" data-quota hidden></p>
    </form>
  `;

  const form = container.querySelector("form");
  const button = form.querySelector("button");
  const quotaLine = form.querySelector("[data-quota]");
  const errorSlot = form.querySelector('[data-error="email"]');

  const input = form.querySelector('input[name="email"]');

  if (email) input.value = email;

  let coolingUntil = 0;

  function startCountdown(seconds, message) {
    clearInterval(countdownTimer);

    let remaining = Math.max(0, Math.round(seconds));

    coolingUntil = Date.now() + remaining * 1000;

    const paint = () => {
      if (remaining <= 0) {
        clearInterval(countdownTimer);
        coolingUntil = 0;
        button.disabled = false;
        quotaLine.hidden = true;

        return;
      }

      button.disabled = true;
      quotaLine.hidden = false;
      quotaLine.textContent = `${message} (${remaining}s)`;
      remaining -= 1;
    };

    paint();
    countdownTimer = setInterval(paint, 1000);
  }

  form.addEventListener("submit", async (event) => {
    event.preventDefault();

    errorSlot.textContent = "";

    const value = input.value.trim();

    if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(value)) {
      errorSlot.textContent = "Enter a valid email address.";

      return;
    }

    setBusy(button, true, "Sending...");

    try {
      const result = await authApi.resendVerification(value);

      quotaLine.hidden = false;
      quotaLine.textContent = `${result.sends_remaining} of 5 verification emails left in this 24-hour window.`;

      if (typeof onChange === "function") onChange(result);
    } catch (error) {
      const retryAfter =
        (error.payload && error.payload.detail && error.payload.detail.retry_after_seconds) ||
        null;

      if (error.status === 429 && retryAfter) {
        errorSlot.textContent = errorMessage(error);

        startCountdown(retryAfter, "You can try again in");
      } else {
        errorSlot.textContent = errorMessage(error);
      }

      if (typeof onChange === "function") onChange(null, error);
    } finally {
      setBusy(button, false);

      // Keep the button locked while the backend's cooldown is still running.
      if (coolingUntil > Date.now()) button.disabled = true;
    }
  });

  return form;
}
