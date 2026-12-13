export type Tokens = { access_token: string; refresh_token: string };
const KEY = "visionx_tokens";
/** Set VITE_API_URL (e.g. https://visionx-api.onrender.com) when frontend and backend are on different hosts. Empty = same origin / dev proxy. */
export const API_BASE: string = ((import.meta as any).env?.VITE_API_URL ?? "").replace(/\/$/, "");
export const wsUrl = (path: string) => (API_BASE ? API_BASE.replace(/^http/, "ws") : `${location.protocol === "https:" ? "wss" : "ws"}://${location.host}`) + path;
const _fetch = window.fetch.bind(window);
window.fetch = (input: any, init?: any) => _fetch(typeof input === "string" && input.startsWith("/") ? API_BASE + input : input, init);
let tokens: Tokens | null = JSON.parse(localStorage.getItem(KEY) || "null");
export const getTokens = () => tokens;
export function setTokens(t: Tokens | null) { tokens = t; t ? localStorage.setItem(KEY, JSON.stringify(t)) : localStorage.removeItem(KEY); }

async function refresh(): Promise<boolean> {
  if (!tokens) return false;
  const r = await fetch("/api/auth/refresh", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ refresh_token: tokens.refresh_token }) });
  if (!r.ok) { setTokens(null); return false; }
  setTokens(await r.json()); return true;
}

export async function api(path: string, init: RequestInit = {}, retry = true): Promise<Response> {
  const headers = new Headers(init.headers);
  if (tokens) headers.set("Authorization", `Bearer ${tokens.access_token}`);
  if (init.body && !(init.body instanceof FormData)) headers.set("Content-Type", "application/json");
  const r = await fetch(path, { ...init, headers });
  if (r.status === 401 && retry && (await refresh())) return api(path, init, false);
  if (r.status === 401) { setTokens(null); window.dispatchEvent(new Event("visionx-logout")); }
  return r;
}
export async function json<T>(path: string, init?: RequestInit): Promise<T> {
  const r = await api(path, init);
  if (!r.ok) { let d = r.statusText; try { const j = await r.json(); d = typeof j.detail === "string" ? j.detail : JSON.stringify(j.detail); } catch {} throw new Error(d); }
  return r.json();
}
export async function download(path: string, filename: string) {
  const r = await api(path); if (!r.ok) throw new Error("Download failed");
  const url = URL.createObjectURL(await r.blob()); const a = document.createElement("a"); a.href = url; a.download = filename; a.click(); URL.revokeObjectURL(url);
}
export async function blobUrl(path: string) { const r = await api(path); if (!r.ok) throw new Error("Not available"); return URL.createObjectURL(await r.blob()); }

export type Det = { label: string; confidence: number; xyxy: number[]; track_id: number | null };
export type Session = { id: number; source_type: string; source_name: string; status: string; progress: number; error: string | null; model: string; summary: any; created_at: string; has_output: boolean };
export type Alert = { id: number; session_id: number | null; kind: string; severity: string; message: string; created_at: string };
export type Summary = { sessions: number; total_detections: number; by_class: Record<string, number>; unique_tracked_objects: number; alerts: number; avg_confidence: number | null };
