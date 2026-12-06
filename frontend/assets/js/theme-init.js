/*
 * Sets the colour scheme before first paint.
 *
 * This used to be an inline <script> in every page. Loading it from a file
 * lets the site run a Content-Security-Policy without 'unsafe-inline' in
 * script-src. It has to stay a blocking (non-deferred) script and stay tiny:
 * it must run before the body renders or the page flashes the wrong theme.
 */
(function () {
  "use strict";

  try {
    var stored = localStorage.getItem("modoup-theme");
    var theme =
      stored ||
      (window.matchMedia("(prefers-color-scheme: dark)").matches
        ? "dark"
        : "light");

    if (theme !== "dark" && theme !== "light") theme = "light";

    document.documentElement.setAttribute("data-theme", theme);
    document.documentElement.style.colorScheme = theme;
  } catch (error) {
    /* Private mode can throw on localStorage; the CSS default applies. */
  }
})();
