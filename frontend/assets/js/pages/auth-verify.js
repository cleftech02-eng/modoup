import { authApi, errorMessage } from "../api.js";
import { mountAuthStory } from "../auth-shell.js";
import { mountResendPanel } from "../resend.js";
import { BRAND_MARK, hydrateIcons, icon, queryParam, setBusy } from "../ui.js";

mountAuthStory({
  highlight: "next move.",
  text: "One click confirms your email and unlocks your account.",
});

hydrateIcons();

const card = document.querySelector("[data-card]");
const token = queryParam("token");
const fallbackEmail = queryParam("email") || "";

function renderStatus({ kind, title, text, spin = false, resend = false, action = null }) {
  const iconName = kind === "error" ? "close" : kind === "info" ? "mail" : "check";

  card.innerHTML = `
    <div class="auth-card__brand">
      ${BRAND_MARK}
      <span>Modo Up</span>
    </div>
    <div class="auth-status${kind === "error" ? " auth-status--error" : ""}">
      ${
        spin
          ? '<span class="auth-spinner" role="status" aria-label="Verifying"></span>'
          : `<span class="auth-status__icon">${icon(iconName)}</span>`
      }
      <h2>${title}</h2>
      <p>${text}</p>
      ${
        action
          ? `<button class="btn btn--brand btn--block" type="button" data-verify-action>${action.label}</button>`
          : ""
      }
      ${resend ? '<div data-resend style="width:100%"></div>' : ""}
      ${
        !resend && !action
          ? '<a class="btn btn--brand btn--block" href="login.html">Continue to log in</a>'
          : ""
      }
    </div>
  `;

  if (action) {
    card.querySelector("[data-verify-action]").addEventListener("click", async (event) => {
      const button = event.currentTarget;
      setBusy(button, true, "Verifying...");
      try {
        const result = await authApi.verifyEmail(token);

        renderStatus({
          kind: "success",
          title: "Email verified",
          text: result.message,
        });
      } catch (error) {
        const message = errorMessage(error);
        const canResend = /expired|used|invalid/i.test(message);

        renderStatus({
          kind: "error",
          title: "We could not verify this link",
          text: canResend
            ? `${message} Request a new link below.`
            : message,
          resend: canResend,
        });
      } finally {
        setBusy(button, false);
      }
    });
  }

  if (resend) {
    mountResendPanel({
      container: card.querySelector("[data-resend]"),
      email: fallbackEmail,
    });
  }
}

if (!token) {
  renderStatus({
    kind: "info",
    title: "Verify your email",
    text: fallbackEmail
      ? `Enter the address you signed up with and we will send a fresh verification link. Each account can receive up to 5 emails in 24 hours.`
      : "Open the verification link from your email. If it expired, request a new one below.",
    resend: true,
  });
} else {
  renderStatus({
    kind: "info",
    title: "Confirm your email",
    text: "Click the button below to verify your address. This keeps email security scanners from using the link before you do.",
    action: { label: "Verify email" },
  });
}