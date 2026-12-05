// CO-Vision PWA: pick district + appliance, show tonight's risk, subscribe to push alerts.
const $ = (id) => document.getElementById(id);
const state = {
  district: localStorage.getItem("district") || "",
  device: localStorage.getItem("device") || "open_chamber",
  lang: localStorage.getItem("lang") || "en",
  relative: localStorage.getItem("relative") === "1",
  label: localStorage.getItem("label") || "",
};
let cfg = null;

function save() {
  for (const k of ["district", "device", "lang", "label"]) localStorage.setItem(k, state[k]);
  localStorage.setItem("relative", state.relative ? "1" : "0");
}

async function api(path, options = {}) {
  const res = await fetch(path, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) throw new Error(`${res.status} ${await res.text()}`);
  return res.json();
}

function b64ToBytes(b64) {
  const pad = "=".repeat((4 - (b64.length % 4)) % 4);
  const raw = atob((b64 + pad).replace(/-/g, "+").replace(/_/g, "/"));
  return Uint8Array.from(raw, (c) => c.charCodeAt(0));
}

// Risk card: the four questions of the case
async function showRisk() {
  if (!state.district) return;
  try {
    const r = await api(`/api/risk?district=${encodeURIComponent(state.district)}&device=${state.device}`);
    const badge = $("risk-level");
    badge.textContent = `${r.level} · ${r.night_index}/100`;
    badge.className = `badge ${r.level}`;
    $("risk").className = `card risk ${r.level}`;
    $("risk-what").textContent = r.what || "—";
    $("risk-when").textContent = r.window
      ? `Tonight ${r.window[0].slice(-5)}–${r.window[1].slice(-5)}`
      : "No dangerous hours expected tonight";
    $("risk-conf").textContent = `${Math.round(r.confidence * 100)}% of forecast scenarios agree`;
    $("risk-action").textContent = r.action || "—";
  } catch (e) {
    $("risk-what").textContent = "Could not load the forecast.";
  }
}

// Location
function locate() {
  const status = $("locate-status");
  if (!navigator.geolocation) { status.textContent = "This browser has no location access."; return; }
  status.textContent = "Finding your district…";
  navigator.geolocation.getCurrentPosition(async (pos) => {
    const { latitude, longitude } = pos.coords;
    const res = await api(`/api/locate?lat=${latitude}&lon=${longitude}`);
    if (!res.district) { status.textContent = "You seem to be outside Almaty. Choose the district from the list."; return; }
    state.district = res.district; $("district").value = res.district; save();
    status.textContent = `Your district: ${res.district}`;
    showRisk(); resubscribeIfActive();
  }, () => { status.textContent = "Location was not allowed. Choose the district from the list."; },
  { enableHighAccuracy: false, timeout: 10000 });
}

// Push
async function registration() {
  return navigator.serviceWorker.register("/sw.js", { scope: "/" });
}

async function currentSubscription() {
  if (!("serviceWorker" in navigator)) return null;
  const reg = await navigator.serviceWorker.getRegistration("/");
  return reg ? reg.pushManager.getSubscription() : null;
}

function pushSupported() {
  return "serviceWorker" in navigator && "PushManager" in window && "Notification" in window;
}

async function subscribe() {
  const status = $("push-status");
  if (!pushSupported()) { status.textContent = "This browser does not support alerts. Use the Telegram bot instead."; return; }
  if (!state.district) { status.textContent = "Choose the district first."; return; }
  if (!cfg.vapid_public_key) { status.textContent = "Server is missing VAPID keys."; return; }
  $("subscribe").disabled = true;
  try {
    const permission = await Notification.requestPermission();
    if (permission !== "granted") { status.textContent = "Notifications are blocked. Allow them in the browser settings."; return; }
    const reg = await registration();
    await navigator.serviceWorker.ready;
    const sub = (await reg.pushManager.getSubscription()) ||
      (await reg.pushManager.subscribe({ userVisibleOnly: true, applicationServerKey: b64ToBytes(cfg.vapid_public_key) }));
    await sendSubscription(sub);
    status.textContent = `Alerts are on for ${state.relative && state.label ? state.label + " · " : ""}${state.district}.`;
  } catch (e) {
    status.textContent = `Could not enable alerts: ${e.message}`;
  } finally {
    $("subscribe").disabled = false;
    refreshButtons();
  }
}

async function sendSubscription(sub) {
  const json = sub.toJSON();
  await api("/api/subscribe", {
    method: "POST",
    body: JSON.stringify({
      subscription: { endpoint: json.endpoint, keys: json.keys },
      district: state.district, device: state.device, lang: state.lang,
      label: state.relative ? state.label.slice(0, 20) : null,
    }),
  });
}

async function resubscribeIfActive() {
  const sub = await currentSubscription();
  if (sub) await sendSubscription(sub).catch(() => {});
}

async function unsubscribe() {
  const sub = await currentSubscription();
  if (sub) {
    await api("/api/unsubscribe", { method: "POST", body: JSON.stringify({ endpoint: sub.endpoint }) }).catch(() => {});
    await sub.unsubscribe();
  }
  $("push-status").textContent = "Alerts are off on this device.";
  refreshButtons();
}

async function testPush() {
  const sub = await currentSubscription();
  if (!sub) return;
  const res = await api("/api/test-push", { method: "POST", body: JSON.stringify({ endpoint: sub.endpoint }) });
  $("push-status").textContent = res.result === "ok" ? "Test alert sent — check your notifications." : `Test failed: ${res.result}`;
}

async function refreshButtons() {
  const sub = await currentSubscription();
  $("test").hidden = !sub; $("unsubscribe").hidden = !sub;
  $("subscribe").textContent = sub ? "🔔 Update alerts" : "🔔 Enable alerts";
}

// UI wiring
function renderDevice() {
  for (const b of document.querySelectorAll("#device button")) {
    b.setAttribute("aria-checked", String(b.dataset.device === state.device));
  }
}

function renderRelative() {
  $("relative").checked = state.relative;
  $("label").hidden = !state.relative;
  $("label").value = state.label;
  $("locate").disabled = state.relative; // GPS is this device's location, not the relative's
}

async function init() {
  cfg = await api("/api/config");
  const params = new URLSearchParams(location.search);
  if (params.get("district")) state.district = params.get("district");

  const sel = $("district");
  sel.append(new Option("Choose district…", ""));
  for (const d of cfg.districts) sel.append(new Option(d.key, d.key));
  sel.value = state.district;
  $("lang").value = state.lang;
  renderDevice(); renderRelative();

  sel.onchange = () => { state.district = sel.value; save(); showRisk(); resubscribeIfActive(); };
  $("lang").onchange = () => { state.lang = $("lang").value; save(); resubscribeIfActive(); };
  $("locate").onclick = locate;
  $("relative").onchange = () => { state.relative = $("relative").checked; save(); renderRelative(); resubscribeIfActive(); };
  $("label").onchange = () => { state.label = $("label").value.trim(); save(); resubscribeIfActive(); };
  for (const b of document.querySelectorAll("#device button")) {
    b.onclick = () => { state.device = b.dataset.device; save(); renderDevice(); showRisk(); resubscribeIfActive(); };
  }
  $("subscribe").onclick = subscribe;
  $("unsubscribe").onclick = unsubscribe;
  $("test").onclick = testPush;

  const isIOS = /iPhone|iPad|iPod/.test(navigator.userAgent);
  const standalone = window.matchMedia("(display-mode: standalone)").matches || navigator.standalone;
  $("ios-hint").hidden = !(isIOS && !standalone);

  if (pushSupported()) { registration().catch(() => {}); }
  refreshButtons();
  showRisk();
}

init().catch((e) => { $("push-status").textContent = `Could not reach the server: ${e.message}`; });
