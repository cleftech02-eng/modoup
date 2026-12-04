(function () {
  "use strict";

  const STORAGE_KEY = "modoup-theme";

  function systemTheme() {
    try {
      return window.matchMedia("(prefers-color-scheme: dark)").matches
        ? "dark"
        : "light";
    } catch (error) {
      return "light";
    }
  }

  function normalize(theme) {
    return theme === "dark" ? "dark" : "light";
  }

  function readStored() {
    try {
      return localStorage.getItem(STORAGE_KEY);
    } catch (error) {
      return null;
    }
  }

  function getTheme() {
    const stored = readStored();

    return normalize(stored || systemTheme());
  }

  function applyTheme(theme) {
    const value = normalize(theme);

    document.documentElement.setAttribute("data-theme", value);
    document.documentElement.style.colorScheme = value;

    try {
      document.documentElement.classList.toggle("theme-dark", value === "dark");
      document.documentElement.classList.toggle("theme-light", value === "light");
    } catch (error) {
      // Ignore DOM class failures during early load.
    }

    window.dispatchEvent(
      new CustomEvent("modoup:theme", { detail: { theme: value } }),
    );

    return value;
  }

  function setTheme(theme) {
    const value = normalize(theme);

    try {
      localStorage.setItem(STORAGE_KEY, value);
    } catch (error) {
      // Storage can be unavailable; the in-memory attribute still applies.
    }

    return applyTheme(value);
  }

  function toggleTheme() {
    return setTheme(getTheme() === "dark" ? "light" : "dark");
  }

  window.ModoTheme = {
    getTheme,
    setTheme,
    toggleTheme,
    applyTheme,
  };

  applyTheme(getTheme());

  try {
    const media = window.matchMedia("(prefers-color-scheme: dark)");

    media.addEventListener("change", (event) => {
      if (!readStored()) {
        applyTheme(event.matches ? "dark" : "light");
      }
    });
  } catch (error) {
    // Older browsers do not support matchMedia change events.
  }
})();