"use strict";
const $ = (s, r = document) => r.querySelector(s);

/* ---------- Backend integration points (no endpoints invented) ----------
 Needs from backend: signup, login, Google ID-token verification, httpOnly-cookie sessions,
 password hashing, email verification, password recovery.
 Needs from provider: Google OAuth client ID -> set window.MODO_GOOGLE_CLIENT_ID. */
const notConfigured = (w) => new Error(`${w} is not connected yet. Backend contract needed.`);
const authClient = {
  async signup() { throw notConfigured("Account creation"); },
  async login() { throw notConfigured("Login"); },
  async googleSignIn() {
    if (!window.MODO_GOOGLE_CLIENT_ID) throw new Error("Google sign-in needs window.MODO_GOOGLE_CLIENT_ID and a backend token-verification endpoint.");
    throw notConfigured("Google token verification"); // load Google Identity Services, POST ID token to backend
  },
};

/* ---------- Validation (usability only; the backend must re-verify) ---------- */
const EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;
const vEmail = (v) => (!v.trim() ? "Enter your email address." : EMAIL.test(v.trim()) ? "" : "Enter a valid email address.");
function vPassword(v) {
  if (!v) return "Enter a password.";
  if (v.length < 8) return "Use at least 8 characters.";
  if (!/[a-z]/.test(v) || !/[A-Z]/.test(v) || !/\d/.test(v)) return "Include upper case, lower case and a number.";
  return "";
}
const validators = {
  signup: (v) => ({
    name: v.name.trim() ? "" : "Enter your full name.",
    email: vEmail(v.email),
    password: vPassword(v.password),
    confirm: !v.confirm ? "Confirm your password." : v.confirm === v.password ? "" : "Passwords don't match.",
  }),
  login: (v) => ({ email: vEmail(v.email), password: v.password ? "" : "Enter your password." }),
};

/* ---------- Form rendering ---------- */
const icon = (n, s = 22) => `<svg class="i" width="${s}" height="${s}" aria-hidden="true"><use href="#${n}"/></svg>`;
const field = (form, name, label, ic, type, auto) => {
  const id = `${form}-${name}`, pw = type === "password";
  return `<div class="field"><label class="sr-only" for="${id}">${label}</label>
    <div class="input">${icon(ic)}<span class="sep"></span>
      <input id="${id}" name="${name}" type="${type}" placeholder="${label}" autocomplete="${auto}" aria-describedby="${id}-err">
      ${pw ? `<button type="button" class="eye" data-eye aria-label="Show password">${icon("eye")}</button>` : ""}
    </div><p class="err" id="${id}-err" role="alert" hidden></p></div>`;
};
const tail = (submit, switchText, switchLabel) => `
  <button class="btn btn--primary" type="submit">${submit} ${icon("arrow", 20)}</button>
  <p class="err err--form" role="alert" data-msg hidden></p>
  <div class="or"><span>OR</span></div>
  <button type="button" class="btn btn--ghost" data-google>
    <svg width="24" height="24" viewBox="0 0 24 24" aria-hidden="true">
      <path fill="#4285F4" d="M23.5 12.3c0-.8-.1-1.5-.2-2.2H12v4.2h6.5a5.6 5.6 0 01-2.4 3.7v3h3.9c2.3-2.1 3.5-5.2 3.5-8.7z"/>
      <path fill="#34A853" d="M12 24c3.2 0 6-1.1 8-2.9l-3.9-3c-1.1.7-2.5 1.2-4.1 1.2-3.1 0-5.8-2.1-6.7-5H1.3v3.1A12 12 0 0012 24z"/>
      <path fill="#FBBC05" d="M5.3 14.3a7.2 7.2 0 010-4.6V6.6H1.3a12 12 0 000 10.8l4-3.1z"/>
      <path fill="#EA4335" d="M12 4.8c1.8 0 3.3.6 4.6 1.8l3.4-3.4A12 12 0 001.3 6.6l4 3.1c.9-2.9 3.6-4.9 6.7-4.9z"/>
    </svg><span>Continue with Google</span></button>
  <p class="switch">${switchText} <button type="button" data-switch>${switchLabel}</button></p>`;

const templates = {
  signup: () => field("signup", "name", "Full name", "user", "text", "name") + field("signup", "email", "Email address", "mail", "email", "email") +
    field("signup", "password", "Password", "lock", "password", "new-password") + field("signup", "confirm", "Confirm password", "lock", "password", "new-password") +
    tail("Create Account", "Already have an account?", "Log in"),
  login: () => field("login", "email", "Email address", "mail", "email", "email") + field("login", "password", "Password", "lock", "password", "current-password") +
    `<div class="forgot"><label class="remember"><input type="checkbox" name="remember"> Remember me</label><button type="button" data-forgot>Forgot password?</button></div>` +
    tail("Log In", "Don't have an account?", "Create an account"),
};

/* ---------- Form behaviour ---------- */
function showErr(form, name, text) {
  const input = form.elements[name], err = $(`#${form.dataset.kind}-${name}-err`, form);
  err.textContent = text; err.hidden = !text;
  input.closest(".input").classList.toggle("has-error", !!text);
  input.setAttribute("aria-invalid", text ? "true" : "false");
}
const setMsg = (form, text) => { const m = $("[data-msg]", form); m.textContent = text; m.hidden = !text; };
function setBusy(form, busy, label) {
  form.dataset.busy = busy ? "1" : "";
  const b = $(".btn--primary", form);
  b.disabled = busy; b.setAttribute("aria-busy", busy);
  if (busy) { b.dataset.html = b.innerHTML; b.textContent = label; } else if (b.dataset.html) b.innerHTML = b.dataset.html;
}

function mountForm(host) {
  const kind = host.dataset.form;
  host.innerHTML = `<form class="form" id="${kind}" data-kind="${kind}" novalidate>${templates[kind]()}</form>`;
  const form = host.firstElementChild;

  form.addEventListener("input", (e) => { if (e.target.name) showErr(form, e.target.name, ""); });

  form.addEventListener("click", (e) => {
    const eye = e.target.closest("[data-eye]");
    if (eye) {
      const input = eye.parentElement.querySelector("input"), show = input.type === "password";
      input.type = show ? "text" : "password";
      eye.setAttribute("aria-label", show ? "Hide password" : "Show password");
      eye.querySelector("use").setAttribute("href", show ? "#eyeOff" : "#eye");
    }
    if (e.target.closest("[data-switch]")) flipTo(kind === "signup" ? "login" : "signup");
    if (e.target.closest("[data-forgot]")) setMsg(form, "Password recovery is not connected yet. Backend contract needed.");
    const g = e.target.closest("[data-google]");
    if (g && !g.disabled) googleAuth(form, g);
  });

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    if (form.dataset.busy) return; // prevent double submits
    const values = Object.fromEntries(new FormData(form));
    const errs = validators[kind](values);
    Object.entries(errs).forEach(([k, t]) => showErr(form, k, t));
    const first = form.querySelector('[aria-invalid="true"]');
    if (first) return first.focus();
    setMsg(form, ""); setBusy(form, true, kind === "signup" ? "Creating…" : "Logging in…");
    try { await authClient[kind](values); } catch (er) { setMsg(form, er.message); } finally { setBusy(form, false); }
  });
}

async function googleAuth(form, btn) {
  const label = $("span", btn), old = label.textContent;
  btn.disabled = true; btn.setAttribute("aria-busy", "true"); label.textContent = "Connecting…"; setMsg(form, "");
  try { await authClient.googleSignIn(); } catch (er) { setMsg(form, er.message); }
  finally { btn.disabled = false; btn.setAttribute("aria-busy", "false"); label.textContent = old; }
}

/* ---------- Card flip (only the card rotates; hidden face is inert) ---------- */
const flip = $("#flip"), faces = { signup: $("#faceSignup"), login: $("#faceLogin") };
function flipTo(side) {
  const login = side === "login";
  flip.classList.toggle("is-login", login);
  faces.signup.inert = login; faces.login.inert = !login;
  faces.signup.setAttribute("aria-hidden", login); faces.login.setAttribute("aria-hidden", !login);
  faces[side].querySelector("input").focus({ preventScroll: true });
}
document.querySelectorAll("[data-form]").forEach(mountForm);
faces.login.inert = true; faces.login.setAttribute("aria-hidden", "true"); // signup is the default face

/* ---------- Dynamic headline: *word* = blue accent, | = line break ---------- */
const PHRASES = ["Make your|*next* move.", "Build your|*future*.", "Level up|your *skills*.", "Your next chapter|starts *here*.", "Learn. Build.|*Compete*."];
const INTERVAL = 4000;
const stage = $(".hl__stage");
stage.innerHTML = PHRASES.map((p) => `<span class="hl__line">${p.split("|").map((l) =>
  `<span class="hl__row">${l.replace(/\*([^*]+)\*/g, "<em>$1</em>")}</span>`).join("")}</span>`).join("");
const lines = [...stage.children];
let cur = 0;
lines[0].classList.add("is-active");
setInterval(() => {
  if (document.hidden) return;
  const prev = cur; cur = (cur + 1) % lines.length;
  lines.forEach((l) => l.classList.remove("is-prev"));
  lines[prev].classList.replace("is-active", "is-prev");
  lines[cur].classList.add("is-active");
}, INTERVAL);

/* ---------- Giant M: use supplied artwork, else show the marked placeholder ---------- */
const mImg = $("#heroM"), mFallback = $("#mFallback");
const useFallback = () => { mImg.hidden = true; mFallback.removeAttribute("hidden"); }; // SVG elements have no .hidden property
mImg.addEventListener("error", useFallback);
if (mImg.complete && mImg.naturalWidth === 0) useFallback();
