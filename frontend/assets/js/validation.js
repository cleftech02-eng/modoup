/** Validation rules shared by the authentication forms. */

const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;

export function isEmail(value) {
  return EMAIL_PATTERN.test(String(value).trim());
}

export function isUsername(value) {
  return /^[A-Za-z0-9_.-]{3,32}$/.test(String(value).trim());
}

/**
 * The backend accepts 8-72 characters. The UI also asks for a letter and a
 * digit so an obviously weak password is caught before the request.
 */
export function passwordProblems(password, fullName = "") {
  const problems = [];

  if (password.length < 8) problems.push("Use at least 8 characters.");
  if (password.length > 72) problems.push("Use 72 characters or fewer.");
  if (!/[A-Za-z]/.test(password)) problems.push("Add at least one letter.");
  if (!/[0-9]/.test(password)) problems.push("Add at least one number.");

  if (fullName && password.toLowerCase() === fullName.trim().toLowerCase()) {
    problems.push("The password cannot be your name.");
  }

  return problems;
}

/** Validate the registration form; returns a map of field -> message. */
export function validateRegistration({ fullName, username, email, password, confirmPassword }) {
  const errors = {};

  if (!fullName || fullName.trim().length < 2) {
    errors.fullName = "Enter your full name (at least 2 characters).";
  }

  if (username && String(username).trim() && !isUsername(username)) {
    errors.username = "Choose a username (3-32 letters, numbers, . _ or -).";
  }

  if (!email || !String(email).trim()) {
    errors.email = "Enter your email address.";
  } else if (!isEmail(email)) {
    errors.email = "Enter a valid email address.";
  }

  const problems = passwordProblems(password, fullName);

  if (problems.length) errors.password = problems.join(" ");

  if (password !== confirmPassword) {
    errors.confirmPassword = "The passwords do not match.";
  }

  return errors;
}

/** Validate the reset form. */
export function validateReset({ password, confirmPassword }) {
  const errors = {};
  const problems = passwordProblems(password);

  if (problems.length) errors.password = problems.join(" ");

  if (password !== confirmPassword) {
    errors.confirmPassword = "The passwords do not match.";
  }

  return errors;
}
