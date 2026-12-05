/**
 * Real HTTP API client for WARROOM AI Backend (/api/v1/*).
 * Unwraps the backend's `{ success, data, meta }` envelope consistently.
 */

const defaultApiBase =
  typeof window !== "undefined" && window.location.port !== "5173"
    ? window.location.origin
    : "http://127.0.0.1:8000";

export const API_BASE_URL = (import.meta.env.VITE_API_URL || defaultApiBase).replace(/\/$/, "");
const TOKEN_KEY = "warroom_jwt_token";

export function getToken() {
  try {
    return localStorage.getItem(TOKEN_KEY) || sessionStorage.getItem(TOKEN_KEY) || "";
  } catch {
    return "";
  }
}

export function setToken(token, remember = true) {
  try {
    localStorage.removeItem(TOKEN_KEY);
    sessionStorage.removeItem(TOKEN_KEY);
    if (token) {
      if (remember) localStorage.setItem(TOKEN_KEY, token);
      else sessionStorage.setItem(TOKEN_KEY, token);
    }
  } catch {
    // ignore storage errors
  }
}

export async function apiRequest(path, { method = "GET", body = null, isForm = false, retryAuth = true } = {}) {
  const token = getToken();
  const headers = {};
  if (token) headers.Authorization = `Bearer ${token}`;
  if (!isForm && body !== null) headers["Content-Type"] = "application/json";

  const res = await fetch(`${API_BASE_URL}${path}`, {
    method,
    headers,
    body: body === null ? undefined : isForm ? body : JSON.stringify(body),
  });

  if (res.status === 204) return null;

  const json = await res.json().catch(() => null);
  if (!res.ok) {
    if (res.status === 401 && !path.startsWith("/api/v1/auth/")) {
      setToken("");
    }
    const firstDetail = json?.error?.details?.errors?.[0];
    const detailMsg = firstDetail
      ? `${firstDetail.loc?.slice(-1)[0] || "Field"}: ${firstDetail.msg}`
      : null;
    const msg = detailMsg || json?.error?.message || json?.detail || `HTTP ${res.status}`;
    throw new Error(msg);
  }

  return json && typeof json === "object" && "data" in json ? json.data : json;
}

export async function login(username, password, remember = true) {
  const data = await apiRequest("/api/v1/auth/login", {
    method: "POST",
    body: { username, password },
    retryAuth: false,
  });
  setToken(data.access_token, remember);
  return data;
}

export async function register(email, username, password, fullName = "War Room Chief", remember = true) {
  const data = await apiRequest("/api/v1/auth/register", {
    method: "POST",
    body: { email, username, password, full_name: fullName },
    retryAuth: false,
  });
  setToken(data.access_token, remember);
  return data;
}

export async function fetchCurrentUser() {
  return apiRequest("/api/v1/auth/me", { retryAuth: false });
}

export async function refreshAuthToken() {
  const data = await apiRequest("/api/v1/auth/refresh", { method: "POST", retryAuth: false });
  if (data?.access_token) {
    const inLocal = Boolean(localStorage.getItem(TOKEN_KEY));
    setToken(data.access_token, inLocal);
  }
  return data;
}

export const warroomApi = {
  health: () => apiRequest("/health", { retryAuth: false }),
  dashboard: () => apiRequest("/api/v1/dashboard/war-room"),

  // Player
  getPlayer: () => apiRequest("/api/v1/players/me"),
  createPlayer: (payload) => apiRequest("/api/v1/players/me", { method: "POST", body: payload }),
  updatePlayer: (payload) => apiRequest("/api/v1/players/me", { method: "PATCH", body: payload }),
  setPreferences: (payload) => apiRequest("/api/v1/players/me/preferences", { method: "PUT", body: payload }),

  // Bases & Analysis
  createBase: (payload) => apiRequest("/api/v1/bases", { method: "POST", body: payload }),
  listBases: () => apiRequest("/api/v1/bases"),
  uploadBaseImage: (baseId, file) => {
    const fd = new FormData();
    fd.append("file", file);
    return apiRequest(`/api/v1/bases/${baseId}/image`, { method: "POST", body: fd, isForm: true });
  },
  runAnalysis: (enemyBaseId, provider = null) =>
    apiRequest("/api/v1/analysis", { method: "POST", body: { enemy_base_id: enemyBaseId, provider } }),

  // Multi-Agent War Room & Strategies & Explanations & Blueprints
  runWarRoom: (payload) => apiRequest("/api/v1/agents/war-room/run", { method: "POST", body: payload }),
  listExecutions: () => apiRequest("/api/v1/agents/executions"),
  listStrategies: () => apiRequest("/api/v1/strategies"),
  selectStrategy: (id) => apiRequest(`/api/v1/strategies/${id}/select`, { method: "POST" }),
  getExplanations: (strategyId) => apiRequest(`/api/v1/explanations/strategy/${strategyId}`),
  createBlueprint: (strategyId) => apiRequest("/api/v1/blueprints", { method: "POST", body: { strategy_id: strategyId } }),
  listBlueprints: () => apiRequest("/api/v1/blueprints?page=1&page_size=1"),
  exportBlueprint: (blueprintId) => apiRequest(`/api/v1/blueprints/${blueprintId}/export`),

  // Companion, Steps, Battles, Progress, History
  listNotifications: () => apiRequest("/api/v1/companion/notifications"),
  markAllRead: () => apiRequest("/api/v1/companion/notifications/read-all", { method: "POST" }),
  createBattle: (payload) => apiRequest("/api/v1/battles", { method: "POST", body: payload }),
  completeStep: (battleId, stepNumber, status = "completed", note = null) =>
    apiRequest(`/api/v1/attack-steps/battles/${battleId}/steps/${stepNumber}/complete`, {
      method: "POST",
      body: { status, note },
    }),
  reportBattleEvent: (battleId, payload) =>
    apiRequest(`/api/v1/progress/${battleId}/events`, { method: "POST", body: payload }),
  completeBattle: (battleId, payload) =>
    apiRequest(`/api/v1/battles/${battleId}/complete`, { method: "POST", body: payload }),
  listHistory: () => apiRequest("/api/v1/history"),

  // Intelligence
  performance: () => apiRequest("/api/v1/performance/dashboard"),
  analyzeBehavior: () => apiRequest("/api/v1/behavior/analyze", { method: "POST" }),
  getBehavior: () => apiRequest("/api/v1/behavior/profile"),
  generateRecommendations: (enemyTownHall = null, limit = 3) =>
    apiRequest("/api/v1/recommendations/generate", {
      method: "POST",
      body: { enemy_town_hall: enemyTownHall, limit },
    }),
  listRecommendations: () => apiRequest("/api/v1/recommendations"),
  submitRecFeedback: (recId, payload) =>
    apiRequest(`/api/v1/recommendations/${recId}/feedback`, { method: "POST", body: payload }),

  // Village & Upgrades
  getVillage: () => apiRequest("/api/v1/village"),
  upsertVillage: (payload) => apiRequest("/api/v1/village", { method: "PUT", body: payload }),
  generateUpgrades: (limit = 10) =>
    apiRequest(`/api/v1/upgrades/priorities/generate?limit=${limit}`, { method: "POST" }),
  listUpgrades: () => apiRequest("/api/v1/upgrades/priorities"),
  planSchedule: (maxItems = 6) =>
    apiRequest("/api/v1/upgrades/schedule/plan", { method: "POST", body: { max_items: maxItems } }),
  listSchedule: () => apiRequest("/api/v1/upgrades/schedule"),

  // Automation
  automationStatus: () => apiRequest("/api/v1/automation/status"),
  runAutomationJob: (jobName) => apiRequest(`/api/v1/automation/jobs/${jobName}/run`, { method: "POST" }),
};
