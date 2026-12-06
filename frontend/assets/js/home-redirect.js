import { readToken } from "./auth.js";

// A signed-in visitor belongs on the dashboard; everyone else logs in.
window.location.replace(readToken() ? "dashboard.html" : "login.html");
