import { API_BASE, REQUEST_TIMEOUT } from "./config.js";

export class ApiError extends Error {
  constructor(status, detail, payload = null) {
    super(messageFromDetail(detail) || `Request failed (${status})`);

    this.name = "ApiError";
    this.status = status;
    this.detail = detail;
    this.payload = payload;
  }
}

let authToken = null;
let unauthorizedHandler = null;

export function setAuthToken(token) {
  authToken = token || null;
}

export function getAuthToken() {
  return authToken;
}

/** Called once with the failing request when the API answers 401. */
export function setUnauthorizedHandler(handler) {
  unauthorizedHandler = handler;
}

/**
 * FastAPI error bodies use a string, a validation array or an object with
 * `message`/`reasons`. Collapse them into one sentence for the UI.
 */
export function messageFromDetail(detail) {
  if (!detail) return null;

  if (typeof detail === "string") return detail;

  if (Array.isArray(detail)) {
    const first = detail[0];

    if (first && first.msg) {
      const field = Array.isArray(first.loc)
        ? first.loc.filter((part) => part !== "body" && part !== "query").join(".")
        : "";

      return field ? `${labelFor(field)}: ${first.msg}` : first.msg;
    }

    return "The submitted data is invalid.";
  }

  if (typeof detail === "object") {
    if (typeof detail.message === "string") return detail.message;

    if (Array.isArray(detail.reasons) && detail.reasons.length) {
      return detail.reasons.join(", ");
    }
  }

  return null;
}

/** Human label for a pydantic field path such as `body.password`. */
function labelFor(field) {
  const name = field.split(".").pop().replace(/_/g, " ");

  return name.charAt(0).toUpperCase() + name.slice(1);
}

/** A message safe to show for anything thrown by this module. */
export function errorMessage(error) {
  if (error instanceof ApiError) return error.message;

  if (error && error.name === "AbortError") {
    return "The request timed out. The API may be waking up - please try again.";
  }

  if (error instanceof TypeError) {
    return "Cannot reach the MODO UP API. Check your connection and try again.";
  }

  if (error instanceof Error && error.message) return error.message;

  return "Something went wrong. Please try again.";
}

async function request(
  path,
  { method = "GET", body, form, auth = true, signal, timeout = REQUEST_TIMEOUT } = {},
) {
  const headers = { Accept: "application/json" };

  if (auth && authToken) headers.Authorization = `Bearer ${authToken}`;

  let payload;

  if (form) {
    headers["Content-Type"] = "application/x-www-form-urlencoded";
    payload = form.toString();
  } else if (body !== undefined) {
    headers["Content-Type"] = "application/json";
    payload = JSON.stringify(body);
  }

  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeout);

  if (signal) {
    if (signal.aborted) controller.abort();
    else signal.addEventListener("abort", () => controller.abort(), { once: true });
  }

  let response;

  try {
    response = await fetch(`${API_BASE}${path}`, {
      method,
      headers,
      body: payload,
      signal: controller.signal,
      cache: "no-store",
    });
  } catch (error) {
    if (error.name === "AbortError" && signal && signal.aborted) throw error;

    throw new ApiError(
      0,
      "Cannot reach the MODO UP API. The server may be starting up - please try again in a moment.",
    );
  } finally {
    clearTimeout(timer);
  }

  if (response.status === 204) return null;

  const text = await response.text();
  let data = null;

  if (text) {
    try {
      data = JSON.parse(text);
    } catch {
      data = text;
    }
  }

  if (!response.ok) {
    if (response.status === 401 && auth) {
      if (unauthorizedHandler) unauthorizedHandler(response);
    }

    const detail =
      data && typeof data === "object" && "detail" in data ? data.detail : data;

    throw new ApiError(response.status, detail || response.statusText, data);
  }

  return data;
}

/* ------------------------------------------------------------------ auth */

export const authApi = {
  signup(input) {
    return request("/auth/signup", { method: "POST", body: input, auth: false });
  },

  login(email, password) {
    const form = new URLSearchParams();
    form.set("username", email);
    form.set("password", password);

    return request("/auth/login", { method: "POST", form, auth: false });
  },

  me(options = {}) {
    return request("/auth/me", options);
  },

  logout() {
    return request("/auth/logout", { method: "POST" });
  },

  googleClientId() {
    return request("/auth/google/client-id", { auth: false });
  },

  loginWithGoogle(idToken) {
    return request("/auth/google", {
      method: "POST",
      body: { token: idToken },
      auth: false,
    });
  },

  requestEmailReset(input) {
    return request("/auth/recovery/email/request", { method: "POST", body: input, auth: false });
  },

  resendVerification(input) {
    return request("/auth/verification/resend", { method: "POST", body: input, auth: false });
  },

  verifyEmail(token) {
    return request(`/auth/verify-email?token=${encodeURIComponent(token)}`, { method: "GET", auth: false });
  },

  confirmEmailReset(input) {
    return request("/auth/recovery/email/confirm", { method: "POST", body: input, auth: false });
  },
};

/* ---------------------------------------------------------------- realms */

export const realmApi = {
  list(options = {}) {
    return request("/realms", options);
  },

  select(realmId) {
    return request("/realms/select", {
      method: "POST",
      body: { realm_id: realmId },
    });
  },

  currentMap(options = {}) {
    return request("/realms/map", options);
  },

  map(realmId, options = {}) {
    return request(`/realms/${realmId}/map`, options);
  },
};

/* --------------------------------------------------------------- lessons */

export const lessonApi = {
  list(options = {}) {
    return request("/lessons", options);
  },

  detail(lessonId, options = {}) {
    return request(`/lessons/${lessonId}`, options);
  },

  complete(lessonId) {
    return request(`/lessons/${lessonId}/complete`, { method: "POST" });
  },

  progress(lessonId) {
    return request(`/lessons/${lessonId}/progress`);
  },

  quiz(lessonId, quizId) {
    const query = quizId ? `?quiz_id=${quizId}` : "";

    return request(`/lessons/${lessonId}/quiz${query}`);
  },

  submitQuiz(lessonId, answers, quizId) {
    const query = quizId ? `?quiz_id=${quizId}` : "";

    return request(`/lessons/${lessonId}/quiz/submit${query}`, {
      method: "POST",
      body: { answers },
    });
  },

  markActivity(lessonId, contentId, status = "viewed") {
    return request(`/lessons/${lessonId}/activities/${contentId}/progress`, {
      method: "POST",
      body: { status },
    });
  },

  submitExercise(lessonId, exerciseId, content, repositoryUrl, language) {
    return request(
      `/lessons/${lessonId}/exercises/${exerciseId}/submit`,
      {
        method: "POST",
        body: {
          content,
          repository_url: repositoryUrl || null,
          language: language || null,
        },
      },
    );
  },
};

/* -------------------------------------------------------------- progress */

export const profileApi = {
  me(options = {}) {
    return request("/profile/me", options);
  },

  notificationPreferences() {
    return request("/profile/notifications");
  },

  updateNotificationPreferences(preferences) {
    return request("/profile/notifications", { method: "PATCH", body: preferences });
  },

  updateAvatar(avatar) {
    return request("/profile/me", { method: "PATCH", body: { avatar } });
  },

  deleteAccount() {
    return request("/profile/me", { method: "DELETE" });
  },
};

export const leaderboardApi = {
  page(limit = 9, offset = 0) {
    return request(`/leaderboard?limit=${limit}&offset=${offset}`);
  },

  me() {
    return request("/leaderboard/me");
  },
};

export const adminApi = {
  stats() {
    return request("/admin/stats");
  },

  students(limit = 50, offset = 0) {
    return request(`/admin/students?limit=${limit}&offset=${offset}`);
  },

  users(params = {}) {
    const qs = new URLSearchParams();
    if (params.q) qs.set("q", params.q);
    if (params.status) qs.set("status", params.status);
    if (params.level) qs.set("level", params.level);
    if (params.role) qs.set("role", params.role);
    if (params.page) qs.set("page", params.page);
    if (params.page_size) qs.set("page_size", params.page_size);
    return request(`/admin/users?${qs.toString()}`);
  },

  user(id) {
    return request(`/admin/users/${id}`);
  },

  updateUser(id, body) {
    return request(`/admin/users/${id}`, { method: "PATCH", body });
  },

  deleteUser(id, hard = false) {
    return request(`/admin/users/${id}?hard=${hard}`, { method: "DELETE" });
  },

  userXp(id) {
    return request(`/admin/users/${id}/xp`);
  },

  adjustXp(id, body) {
    return request(`/admin/users/${id}/xp/adjust`, { method: "POST", body });
  },

  auditLogs(page = 1, pageSize = 50) {
    return request(`/admin/audit-logs?page=${page}&page_size=${pageSize}`);
  },

  realms() {
    return request("/admin/realms");
  },

  createRealm(body) {
    return request("/admin/realms", { method: "POST", body });
  },

  updateRealm(id, body) {
    return request(`/admin/realms/${id}`, { method: "PATCH", body });
  },

  deleteRealm(id) {
    return request(`/admin/realms/${id}`, { method: "DELETE" });
  },

  tracks() {
    return request("/admin/tracks?page=1&page_size=100");
  },

  track(id) {
    return request(`/admin/tracks/${id}`);
  },

  createTrack(body) {
    return request("/admin/tracks", { method: "POST", body });
  },

  updateTrack(id, body) {
    return request(`/admin/tracks/${id}`, { method: "PATCH", body });
  },

  deleteTrack(id) {
    return request(`/admin/tracks/${id}`, { method: "DELETE" });
  },

  trackModules(trackId) {
    return request(`/admin/tracks/${trackId}/modules`);
  },

  createModule(trackId, body) {
    return request(`/admin/tracks/${trackId}/modules`, { method: "POST", body });
  },

  updateModule(id, body) {
    return request(`/admin/modules/${id}`, { method: "PATCH", body });
  },

  deleteModule(id) {
    return request(`/admin/modules/${id}`, { method: "DELETE" });
  },

  moduleLessons(moduleId) {
    return request(`/admin/modules/${moduleId}/lessons`);
  },

  lesson(id) {
    return request(`/admin/lessons/${id}`);
  },

  createLesson(moduleId, body) {
    return request(`/admin/modules/${moduleId}/lessons`, { method: "POST", body });
  },

  updateLesson(id, body) {
    return request(`/admin/lessons/${id}`, { method: "PATCH", body });
  },

  deleteLesson(id) {
    return request(`/admin/lessons/${id}`, { method: "DELETE" });
  },

  lessonContents(lessonId) {
    return request(`/admin/lessons/${lessonId}/contents`);
  },

  createContent(lessonId, body) {
    return request(`/admin/lessons/${lessonId}/contents`, { method: "POST", body });
  },

  updateContent(id, body) {
    return request(`/admin/contents/${id}`, { method: "PATCH", body });
  },

  deleteContent(id) {
    return request(`/admin/contents/${id}`, { method: "DELETE" });
  },

  quiz(id) {
    return request(`/admin/quizzes/${id}`);
  },

  createQuiz(lessonId, body) {
    return request(`/admin/lessons/${lessonId}/quizzes`, { method: "POST", body });
  },

  createExam(moduleId, body) {
    return request(`/admin/modules/${moduleId}/exam`, { method: "POST", body });
  },

  updateQuiz(id, body) {
    return request(`/admin/quizzes/${id}`, { method: "PATCH", body });
  },

  deleteQuiz(id) {
    return request(`/admin/quizzes/${id}`, { method: "DELETE" });
  },

  createQuestion(quizId, body) {
    return request(`/admin/quizzes/${quizId}/questions`, { method: "POST", body });
  },

  updateQuestion(id, body) {
    return request(`/admin/questions/${id}`, { method: "PATCH", body });
  },

  deleteQuestion(id) {
    return request(`/admin/questions/${id}`, { method: "DELETE" });
  },

  createOption(questionId, body) {
    return request(`/admin/questions/${questionId}/options`, { method: "POST", body });
  },

  updateOption(id, body) {
    return request(`/admin/options/${id}`, { method: "PATCH", body });
  },

  deleteOption(id) {
    return request(`/admin/options/${id}`, { method: "DELETE" });
  },

  quizAttempts(quizId) {
    return request(`/admin/quizzes/${quizId}/attempts`);
  },

  exercises() {
    return request("/admin/exercises");
  },

  createExercise(lessonId, body) {
    return request(`/admin/lessons/${lessonId}/exercises`, { method: "POST", body });
  },

  updateExercise(id, body) {
    return request(`/admin/exercises/${id}`, { method: "PATCH", body });
  },

  deleteExercise(id) {
    return request(`/admin/exercises/${id}`, { method: "DELETE" });
  },

  projects() {
    return request("/admin/projects");
  },

  createProject(body) {
    return request("/admin/projects", { method: "POST", body });
  },

  updateProject(id, body) {
    return request(`/admin/projects/${id}`, { method: "PATCH", body });
  },

  deleteProject(id) {
    return request(`/admin/projects/${id}`, { method: "DELETE" });
  },

  projectSubmissions() {
    return request("/admin/project-submissions");
  },

  reviewSubmission(id, body) {
    return request(`/admin/project-submissions/${id}`, { method: "PATCH", body });
  },

  badges() {
    return request("/admin/badges");
  },

  createBadge(body) {
    return request("/admin/badges", { method: "POST", body });
  },

  updateBadge(id, body) {
    return request(`/admin/badges/${id}`, { method: "PATCH", body });
  },

  deleteBadge(id) {
    return request(`/admin/badges/${id}`, { method: "DELETE" });
  },

  sendAnnouncement(input) {
    return request("/admin/announcements", { method: "POST", body: input });
  },
};

export const activityApi = {
  feed(limit = 20) {
    return request(`/activity?limit=${limit}`);
  },
};

export const achievementApi = {
  catalogue() {
    return request("/achievements");
  },

  mine() {
    return request("/achievements/me");
  },
};

export const trackApi = {
  list(options = {}) {
    return request("/learning-tracks", options);
  },
};

/* --------------------------------------------------------------- drafts */

export const draftApi = {
  get(lessonId) {
    return request(`/lessons/${lessonId}/draft`);
  },

  save(lessonId, payload) {
    return request(`/lessons/${lessonId}/draft`, {
      method: "PUT",
      body: payload,
    });
  },
};

/* ----------------------------------------------------------- diagnostics */

export const diagnosticApi = {
  submit(moduleId, answers) {
    return request(`/phases/${moduleId}/diagnostic`, {
      method: "POST",
      body: { answers },
    });
  },
};

/* -------------------------------------------------------------- mastery */

export const masteryApi = {
  get(moduleId) {
    return request(`/phases/${moduleId}/mastery`);
  },
};

/* ----------------------------------------------------------------- exam */

export const examApi = {
  get(moduleId) {
    return request(`/phases/${moduleId}/exam`);
  },

  submit(moduleId, answers) {
    return request(`/phases/${moduleId}/exam/submit`, {
      method: "POST",
      body: { answers },
    });
  },
};
