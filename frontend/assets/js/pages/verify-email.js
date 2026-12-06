import { authApi, errorMessage } from "../api.js";

const params = new URLSearchParams(window.location.search);
const token = params.get("token");
const status = document.querySelector("[data-status]");
const alertSlot = document.querySelector("[data-alert]");

if (token) {
  try {
    await authApi.verifyEmail(token);
    if (status) status.textContent = "Your email is verified. You can now log in.";
  } catch (err) {
    if (alertSlot) {
      alertSlot.hidden = false;
      alertSlot.textContent =
        errorMessage(err) || "Invalid or expired verification link.";
    }
  }
} else if (status) {
  status.textContent =
    "Enter your email and request a new verification link if needed.";
}

const resendBtn = document.querySelector("[data-resend]");

if (resendBtn) {
  resendBtn.addEventListener("click", async () => {
    const email = window.prompt("Email address");
    if (!email) return;

    try {
      await authApi.resendVerification({ email });
      if (status) {
        status.textContent =
          "If the account exists, a verification link has been sent.";
      }
    } catch (err) {
      if (alertSlot) {
        alertSlot.hidden = false;
        alertSlot.textContent = errorMessage(err);
      }
    }
  });
}
