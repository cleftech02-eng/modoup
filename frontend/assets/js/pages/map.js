/**
 * Realm map controller.
 *
 * The scene itself is the project's `modo-up-3d` map: five SVG islands over the
 * painted valley, upgraded to real 3D geometry by the Three.js layer in
 * `map-3d.js`. This module is only the wiring:
 *
 *   - fill each island slot from `/realms` (name, state, accent stays scoped to
 *     the slot so the art reads correctly),
 *   - keep realms that are not open yet on the map as visible, inert islands,
 *   - drive the HUD from the student's real profile,
 *   - on click, register the realm and its track on the account, then open the
 *     student's homeboard.
 */

import "./map-3d.js";

import { errorMessage, profileApi, realmApi, trackApi } from "../api.js";
import { requireUser } from "../auth.js";
import { escapeHtml, formatNumber, initials, toast } from "../ui.js";

const user = await requireUser();

const slots = Array.from(document.querySelectorAll(".realm[data-slot]"));
const hint = document.querySelector("[data-map-hint]");

let realms = [];
let tracks = [];
let selectedRealmId = null;

if (user) {
  start(user);
}

async function start(currentUser) {
  renderIdentity(currentUser);

  const [realmsResult, tracksResult, profileResult] = await Promise.allSettled([
    realmApi.list(),
    trackApi.list(),
    profileApi.me(),
  ]);

  if (profileResult.status === "fulfilled" && profileResult.value) {
    renderLevel(profileResult.value);
    selectedRealmId = profileResult.value.realm ? profileResult.value.realm.id : null;
  }

  if (realmsResult.status === "rejected") {
    hint.textContent = errorMessage(realmsResult.reason);
    hint.hidden = false;

    return;
  }

  // Every island stays on the map. Realms that are open fill their slot; the
  // remaining islands show the realm they will hold.
  realms = realmsResult.value.slice(0, slots.length);
  tracks = tracksResult.status === "fulfilled" ? tracksResult.value : [];

  render();
}

function renderIdentity(currentUser) {
  const avatar = document.querySelector("#hud-avatar");
  const name = document.querySelector("[data-map-name]");

  if (avatar) {
    avatar.innerHTML = currentUser.avatar
      ? `<img src="${currentUser.avatar}" alt="">`
      : escapeHtml(initials(currentUser.full_name));
  }
  if (name) name.textContent = currentUser.full_name.split(/\s+/)[0];
}

function renderLevel(profile) {
  const level = document.querySelector("#hud-level");
  const xp = document.querySelector("#hud-xp");
  const fill = document.querySelector("#hud-fill");
  const bar = document.querySelector("#hud-bar");

  const perLevel = Math.max(1, Math.round(profile.xp_for_next_level / Math.max(profile.level, 1)));
  const intoLevel = Math.max(0, profile.xp - (profile.level - 1) * perLevel);
  const progress = Math.min(100, Math.round((intoLevel / perLevel) * 100));

  level.textContent = String(profile.level);
  xp.textContent = formatNumber(profile.xp);
  fill.style.width = `${progress}%`;
  bar.setAttribute("aria-valuenow", String(progress));
}

function trackFor(realm) {
  return tracks.find((track) => track.realm_id === realm.id) || null;
}

function statusFor(realm) {
  if (realm.id === selectedRealmId) return "Registered ✓";
  if (realm.is_available === false) return "Inactive";

  const track = trackFor(realm);

  return track ? `${formatNumber(track.lesson_count)} lessons` : `${formatNumber(realm.xp_reward)} XP`;
}

function render() {
  slots.forEach((slot, index) => {
    const realm = realms[index];
    const status = slot.querySelector(".pill small");

    if (!realm) {
      // A reserved island: visible on the map, but not selectable yet.
      slot.hidden = false;
      slot.dataset.realm = "";
      slot.classList.remove("is-registered", "is-active", "is-busy");
      slot.classList.add("is-placeholder");
      slot.setAttribute("aria-disabled", "true");
      slot.setAttribute(
        "aria-label",
        `${slot.querySelector(".pill b").textContent} — coming soon`,
      );

      if (status) status.textContent = "Coming soon";

      const explain = () =>
        toast("This realm opens later in the MODO UP journey.", "info");

      slot.onclick = explain;
      slot.onkeydown = (event) => {
        if (event.key === "Enter" || event.key === " ") {
          event.preventDefault();
          explain();
        }
      };

      return;
    }

    slot.hidden = false;
    slot.dataset.realm = String(realm.id);

    const name = slot.querySelector(".pill b");

    if (name) name.textContent = realm.name;
    if (status) status.textContent = statusFor(realm);

    const registered = realm.id === selectedRealmId;
    const active = realm.is_available !== false;

    slot.classList.remove("is-placeholder");
    slot.classList.toggle("is-registered", registered);
    slot.classList.toggle("is-active", active);
    slot.classList.toggle("is-locked", !active);
    slot.setAttribute("aria-pressed", String(registered));
    slot.removeAttribute("aria-disabled");
    slot.setAttribute(
      "aria-label",
      `${realm.name} — ${statusFor(realm)}${active ? ". Click to register." : "."}`,
    );

    slot.onclick = () => choose(realm, slot);
    slot.onkeydown = (event) => {
      if (event.key === "Enter" || event.key === " ") {
        event.preventDefault();
        choose(realm, slot);
      }
    };
  });

  updateHint();
}

function updateHint() {
  const selected = realms.find((realm) => realm.id === selectedRealmId);

  if (!selected) {
    hint.textContent = "Click a realm to open your homeboard.";

    return;
  }

  const track = trackFor(selected);

  hint.textContent = track
    ? `${selected.name} · ${track.name}. Click the island to open your homeboard.`
    : `${selected.name} registered. Click the island to open your homeboard.`;
}

async function choose(realm, slot) {
  if (realm.is_available === false) {
    toast(`${realm.name} is not open yet.`, "info");

    return;
  }

  slot.classList.add("is-busy");

  try {
    if (realm.id !== selectedRealmId) {
      await realmApi.select(realm.id);

      selectedRealmId = realm.id;
      document.dispatchEvent(
        new CustomEvent("realm:select", {
          detail: { index: slots.indexOf(slot), realm: realm.slug },
        }),
      );
    }

    toast(`${realm.name} selected. Opening your homeboard…`, "success");
    window.location.href = "dashboard.html";
  } catch (error) {
    toast(errorMessage(error), "error");
    slot.classList.remove("is-busy");
  }
}
