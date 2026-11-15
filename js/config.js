/**
 * Lê WORKER_URL de variável injetada no build.
 * Fundamento: elimina hardcoded/localStorage; Cloudflare Pages expõe env vars no build.
 */
export const WORKER_URL = import.meta.env?.VITE_WORKER_URL
  ?? window.__WORKER_URL__
  ?? '';

export function requireWorkerUrl() {
  if (!WORKER_URL) {
    console.warn('[config] WORKER_URL ausente. Usando fallback estático.');
    return null;
  }
  return WORKER_URL;
}
