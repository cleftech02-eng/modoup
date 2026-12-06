import { errorMessage } from "../api.js";
import { authApi } from "../api.js";
import { mountAuthStory, redirectIfSignedIn, safeNext } from "../auth-shell.js";
import { login, loginWithGoogle, signup } from "../auth.js";
import { mountGoogleButton } from "../google.js";
import {
  GOOGLE_MARK,
  clearFieldErrors,
  escapeHtml,
  hydrateIcons,
  setBusy,
  setFieldError,
  showAlert,
  wirePasswordToggle,
} from "../ui.js";
import { isEmail, isUsername, passwordProblems, validateRegistration } from "../validation.js";

// ---------- Headline rotation ----------
const PHRASES = [
  "Learn new|*skills*.",
  "Build real|*projects*.",
  "Challenge|your *limits*.",
  "Compete with|*friends*.",
  "Level up your|*future*.",
];
const INTERVAL = 4000;

function initHeadline() {
  const stage = document.querySelector(".hl__stage");
  if (!stage) return;
  stage.innerHTML = PHRASES.map((p) =>
    `<span class="hl__line">${p.split("|").map((l) => `<span class="hl__row">${l.replace(/\*([^*]+)\*/g, "<em>$1</em>")}</span>`).join("")}</span>`,
  ).join("");
  const lines = [...stage.children];
  let cur = 0;
  if (lines[0]) lines[0].classList.add("is-active");

  // Reduced motion: keep the first phrase on screen instead of rotating.
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;

  setInterval(() => {
    if (document.hidden) return;
    const prev = cur;
    cur = (cur + 1) % lines.length;
    lines.forEach((l) => l.classList.remove("is-prev"));
    if (lines[prev]) lines[prev].classList.replace("is-active", "is-prev");
    if (lines[cur]) lines[cur].classList.add("is-active");
  }, INTERVAL);
}

// ---------- Flip ----------
const flip = document.getElementById("flip");
const faces = { signup: document.getElementById("faceSignup"), login: document.getElementById("faceLogin") };

function flipTo(side) {
  const toLogin = side === "login";
  if (flip) flip.classList.toggle("is-login", toLogin);
  if (faces.signup) {
    faces.signup.inert = toLogin;
    faces.signup.setAttribute("aria-hidden", String(toLogin));
  }
  if (faces.login) {
    faces.login.inert = !toLogin;
    faces.login.setAttribute("aria-hidden", String(!toLogin));
  }
  const target = faces[side];
  const firstInput = target && target.querySelector("input");
  if (firstInput) {
    try { firstInput.focus({ preventScroll: true }); } catch { firstInput.focus(); }
  }
}

// ---------- Helpers ----------
function field(form, name, label, iconId, type, autocomplete) {
  const id = `${form}-${name}`;
  const pw = type === "password";
  return `
    <div class="field">
      <label class="sr-only" for="${id}">${label}</label>
      <div class="input">
        <svg class="i" aria-hidden="true"><use href="#${iconId}"/></svg>
        <span class="sep"></span>
        <input id="${id}" name="${name}" type="${type}" placeholder="${label}" autocomplete="${autocomplete}" aria-describedby="${id}-err" />
        ${pw ? `<button type="button" class="eye" data-eye aria-label="Show password"><svg class="i" aria-hidden="true"><use href="#eye"/></svg></button>` : ""}
      </div>
      <p class="err" id="${id}-err" data-error="${name}" role="alert" hidden></p>
    </div>`;
}

function tail(submitLabel) {
  return `
    <button class="btn btn--primary btn--hero" type="submit">${submitLabel} <svg class="i" aria-hidden="true"><use href="#arrow"/></svg></button>
    <p class="err err--form" role="alert" data-msg hidden></p>
    <div class="or"><span>OR</span></div>
    <div class="google-slot" data-google-slot></div>
  `;
}

function mountForms() {
  const signupHost = document.querySelector('[data-form="signup"]');
  const loginHost = document.querySelector('[data-form="login"]');
  if (signupHost) {
    signupHost.innerHTML = `<form class="form" id="signup" data-kind="signup" novalidate>
      ${field("signup", "name", "Full name", "user", "text", "name")}
      ${field("signup", "email", "Email address", "mail", "email", "email")}
      ${field("signup", "password", "Password", "lock", "password", "new-password")}
      ${field("signup", "confirm", "Confirm password", "lock", "password", "new-password")}
      ${tail("Create Account")}
      <p class="switch">Already have an account? <button type="button" data-switch>Log in</button></p>
    </form>
    <div class="auth-success" data-success hidden></div>`;
  }
  if (loginHost) {
    loginHost.innerHTML = `<form class="form" id="login" data-kind="login" novalidate>
      ${field("login", "identifier", "Username or email", "user", "text", "username")}
      ${field("login", "password", "Password", "lock", "password", "current-password")}
      <div class="forgot">
        <label class="remember"><input type="checkbox" name="remember"> Remember me</label>
        <button type="button" data-forgot>Forgot password?</button>
      </div>
      ${tail("Log In")}
      <p class="switch">Don't have an account? <button type="button" data-switch>Create an account</button></p>
    </form>`;
  }
}

function showErr(form, name, text) {
  const input = form.elements[name];
  const err = form.querySelector(`#${form.dataset.kind}-${name}-err`) || form.querySelector(`#${form.id}-${name}-err`);
  if (err) { err.textContent = text; err.hidden = !text; }
  if (input) {
    const wrapper = input.closest(".input");
    if (wrapper) wrapper.classList.toggle("has-error", !!text);
    input.setAttribute("aria-invalid", text ? "true" : "false");
  }
}

const setMsg = (form, text) => {
  const m = form.querySelector("[data-msg]");
  if (!m) return;
  m.textContent = text;
  m.hidden = !text;
};

function setBusyForm(form, busy, label) {
  const b = form.querySelector(".btn--primary");
  if (!b) return;
  if (busy) {
    b.dataset.idleHtml = b.innerHTML;
    b.disabled = true;
    b.setAttribute("aria-busy", "true");
    b.textContent = label;
  } else {
    b.disabled = false;
    b.removeAttribute("aria-busy");
    if (b.dataset.idleHtml) b.innerHTML = b.dataset.idleHtml;
  }
}

function wireEyeButtons(root) {
  root.querySelectorAll("[data-eye]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const input = btn.parentElement.querySelector("input");
      const reveal = input.type === "password";
      input.type = reveal ? "text" : "password";
      btn.setAttribute("aria-label", reveal ? "Hide password" : "Show password");
      const use = btn.querySelector("use");
      if (use) use.setAttribute("href", reveal ? "#eyeOff" : "#eye");
    });
  });
}

function wireSwitchButtons() {
  document.querySelectorAll("[data-switch]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const form = btn.closest("form");
      const kind = form && form.dataset.kind;
      flipTo(kind === "signup" ? "login" : "signup");
    });
  });
}

function wireForgot() {
  document.querySelectorAll("[data-forgot]").forEach((btn) => {
    btn.addEventListener("click", () => {
      window.location.href = "forgot-password.html";
    });
  });
}

// ---------- Mascot ----------
let celebrateMascot = () => {};

function initMascot() {
  const frame = document.querySelector("[data-mascot]");
  if (!frame) return;

  const say = document.querySelector("[data-mascot-say]");
  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)");
  let moodTimer = 0;
  let sayTimer = 0;
  let lastTyping = 0;

  const speak = (text, hold = 4200) => {
    if (!say) return;
    window.clearTimeout(sayTimer);
    if (!text) {
      say.hidden = true;
      return;
    }
    say.textContent = text;
    say.hidden = false;
    sayTimer = window.setTimeout(() => {
      say.hidden = true;
    }, hold);
  };

  const setMood = (mood, duration = 0) => {
    window.clearTimeout(moodTimer);
    frame.dataset.mood = mood;
    if (duration > 0 && !reduced.matches) {
      moodTimer = window.setTimeout(() => {
        frame.dataset.mood = "idle";
      }, duration);
    }
  };

  const react = (mood, message, duration = 1100) => {
    setMood(mood, duration);
    if (message) speak(message);
  };

  setMood("arriving");
  speak("Hi, I'm Mimo. Let's level up!", 5200);
  window.setTimeout(() => {
    if (frame.dataset.mood === "arriving") setMood("idle");
  }, 1000);

  const signup = document.getElementById("signup");
  const login = document.getElementById("login");

  const fields = {
    name: signup && signup.elements.name,
    email: signup && signup.elements.email,
    password: signup && signup.elements.password,
    identifier: login && login.elements.identifier,
    loginPassword: login && login.elements.password,
  };

  fields.name?.addEventListener("focus", () => react("curious", "Great name!"));
  fields.email?.addEventListener("focus", () => react("curious", "I'll keep that safe."));
  fields.password?.addEventListener("focus", () => react("playful", "Make it strong!"));
  fields.identifier?.addEventListener("focus", () => react("curious", "Welcome back!"));
  fields.loginPassword?.addEventListener("focus", () => react("playful", "Good to see you!"));

  [fields.name, fields.email, fields.password].forEach((input) => {
    input?.addEventListener("input", () => {
      const now = Date.now();
      if (now - lastTyping < 900) return;
      lastTyping = now;
      react(input === fields.password ? "playful" : "curious", null, 700);
    });
  });

  // The mascot artwork is a single image, so a hidden password makes the bear
  // turn away instead of pretending to cover eyes it does not have.
  document.addEventListener("click", (event) => {
    const eye = event.target.closest("[data-eye]");
    if (!eye) return;
    const input = eye.parentElement && eye.parentElement.querySelector("input");
    if (!input) return;
    if (input.type === "password") react("shy", "Okay, I won't peek!", 1500);
    else react("playful", "Peekaboo!", 900);
  });

  celebrateMascot = () => {
    setMood("celebrate");
    speak("You're in! Let's go!", 6000);
    window.setTimeout(() => {
      if (frame.dataset.mood === "celebrate") setMood("idle");
    }, 1900);
  };
}

function showSuccess({ email }) {
  const form = document.getElementById("signup");
  const successPanel = document.querySelector("[data-success]");
  if (!form || !successPanel) return;
  form.hidden = true;
  successPanel.hidden = false;
  celebrateMascot();
  const emailLine = email ? `We sent a verification link to <strong>${escapeHtml(email)}</strong>.` : "We sent a verification link to your email.";
  successPanel.innerHTML = `
    <div class="auth-status">
      <span class="auth-status__icon"><svg class="i" aria-hidden="true"><use href="#check"/></svg></span>
      <h2>Check your email</h2>
      <p>${emailLine} Click the link to verify your account, then log in.</p>
      <button class="btn btn--ghost btn--block" type="button" data-resend-verification>Resend verification link</button>
      <button class="btn btn--primary btn--block" type="button" data-go-login>Go to log in</button>
    </div>`;
  const resend = successPanel.querySelector("[data-resend-verification]");
  if (resend) {
    resend.addEventListener("click", async () => {
      resend.disabled = true;
      try {
        const result = await authApi.resendVerification({ email });
        const message = result && result.message ? result.message : "Verification link sent";
        resend.textContent = message;
        if (/too many/i.test(message)) {
          // The backend remains authoritative; this only improves usability.
          window.setTimeout(() => {
            resend.disabled = false;
            resend.textContent = "Resend verification link";
          }, 60000);
        } else {
          window.setTimeout(() => {
            resend.disabled = false;
            resend.textContent = "Resend verification link";
          }, 5000);
        }
      } catch {
        resend.textContent = "Could not resend";
        window.setTimeout(() => {
          resend.disabled = false;
          resend.textContent = "Resend verification link";
        }, 5000);
      }
    });
  }
  const goLogin = successPanel.querySelector("[data-go-login]");
  if (goLogin) goLogin.addEventListener("click", () => flipTo("login"));
}

function initSignupForm() {
  const form = document.getElementById("signup");
  if (!form) return;
  const alertSlot = form.parentElement.querySelector("[data-alert]") || document.querySelector("[data-alert]");
  // alert slot may not exist; create one above form if needed
  let alertEl = document.querySelector(".auth .alert[data-alert]");
  // We'll just use a container
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    clearFieldErrors(form);
    const alertNode = document.querySelector("[data-alert]");
    if (alertNode) showAlert(alertNode, "");

    const data = {
      fullName: form.name.value,
      email: form.email.value,
      password: form.password.value,
      confirmPassword: form.confirm.value,
    };

    const errors = validateRegistration(data);
    if (Object.keys(errors).length) {
      const mapped = {};
      if (errors.fullName) mapped.name = errors.fullName;
      if (errors.email) mapped.email = errors.email;
      if (errors.password) mapped.password = errors.password;
      if (errors.confirmPassword) mapped.confirm = errors.confirmPassword;
      Object.entries(mapped).forEach(([field, message]) => setFieldError(form, field, message));
      const firstInvalid = form.querySelector('[aria-invalid="true"]');
      if (firstInvalid) firstInvalid.focus();
      return;
    }

    const button = form.querySelector(".btn--primary");
    setBusyForm(form, true, "Creating account...");
    try {
      const result = await signup({
        fullName: data.fullName,
        email: data.email,
        password: data.password,
      });
      showSuccess({
        email: (data.email || "").trim().toLowerCase(),
      });
    } catch (error) {
      const alertNode2 = document.querySelector("[data-alert]");
      if (error.status === 400) {
        const message = errorMessage(error);
        if (/registered|exists/i.test(message)) {
          setFieldError(form, "email", "That email is already registered. Try logging in.");
        } else if (alertNode2) {
          showAlert(alertNode2, message, "error");
        }
      } else if (error.status === 422) {
        if (alertNode2) showAlert(alertNode2, errorMessage(error), "error");
      } else if (error.status === 429) {
        if (alertNode2) showAlert(alertNode2, "Too many attempts. Please wait a moment and try again.", "error");
      } else {
        if (alertNode2) showAlert(alertNode2, errorMessage(error), "error");
      }
    } finally {
      setBusyForm(form, false);
    }
  });

  form.addEventListener("input", (e) => {
    if (e.target.name) showErr(form, e.target.name, "");
  });
}

function initLoginForm() {
  const form = document.getElementById("login");
  if (!form) return;
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    clearFieldErrors(form);
    const alertNode = document.querySelector("[data-alert]");
    if (alertNode) showAlert(alertNode, "");

    const identifier = form.identifier.value.trim();
    const password = form.password.value;
    let invalid = false;
    if (!identifier) { setFieldError(form, "identifier", "Enter your username or email."); invalid = true; }
    if (!password) { setFieldError(form, "password", "Enter your password."); invalid = true; }
    if (invalid) return;

    const rememberInput = form.querySelector('input[name="remember"]');
    const button = form.querySelector(".btn--primary");
    setBusyForm(form, true, "Logging in...");
    try {
      await login(identifier, password, !!(rememberInput && rememberInput.checked));
      window.location.replace(safeNext());
    } catch (error) {
      const alertNode2 = document.querySelector("[data-alert]");
      if (error.status === 401) {
        if (alertNode2) showAlert(alertNode2, "Incorrect username or password.", "error");
      } else if (error.status === 429) {
        if (alertNode2) showAlert(alertNode2, "Too many failed attempts. Please wait before trying again.", "error");
      } else {
        if (alertNode2) showAlert(alertNode2, errorMessage(error), "error");
      }
    } finally {
      setBusyForm(form, false);
    }
  });

  form.addEventListener("input", (e) => {
    if (e.target.name) showErr(form, e.target.name, "");
  });
}

// ---------- Init ----------
mountForms();
wireEyeButtons(document);
wireSwitchButtons();
wireForgot();
initHeadline();
initMascot();

// alert slot: insert into each face? We'll add a shared alert at top of flip? Instead place alert inside forms? Existing forms expect data-alert. Create an alert element inside each face before form.
// Simpler: add alert element to each face.
initSignupForm();
initLoginForm();

// initial state
const initialLogin = document.body.dataset.authInitial === "login" || (flip && flip.classList.contains("is-login"));
if (initialLogin) {
  if (flip) flip.classList.add("is-login");
  flipTo("login");
} else {
  if (faces.signup) { faces.signup.inert = false; faces.signup.setAttribute("aria-hidden", "false"); }
  if (faces.login) { faces.login.inert = true; faces.login.setAttribute("aria-hidden", "true"); }
}

// Google
const googleSlots = document.querySelectorAll("[data-google-slot]");
redirectIfSignedIn().then((signedIn) => {
  if (signedIn) return;
  googleSlots.forEach((slot) => {
    const form = slot.closest(".face");
    const rememberInput = form && form.querySelector('input[name="remember"]');
    mountGoogleButton({
      slot,
      remember: Boolean(rememberInput && rememberInput.checked),
      onSignedIn: () => window.location.replace(form && form.id === "faceLogin" ? safeNext() : "dashboard.html"),
      onError: (error) => {
        const alertNode = form && form.querySelector("[data-alert]");
        if (alertNode) showAlert(alertNode, errorMessage(error), "error");
      },
    });
  });
});

// Reduced motion: disable headline transitions? CSS handles animations; JS interval still swaps classes but transition-duration 0.001ms. Fine.
