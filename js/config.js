/**
 * Resolve a WORKER_URL a partir de configuração injetada no build.
 *
 * Fontes (em ordem): import.meta.env.VITE_WORKER_URL (se houver bundler) e
 * globalThis.__WORKER_URL__ (js/env.js, gerado por scripts/build.py).
 * Nunca lê de localStorage nem de literal no código.
 */

/** Aceita somente URLs https:// com host; qualquer outra coisa vira ''. */
export function normalizeWorkerUrl(value) {
  if (typeof value !== 'string') return '';
  const trimmed = value.trim();
  if (!trimmed) return '';
  try {
    const url = new URL(trimmed);
    if (url.protocol !== 'https:' || !url.hostname) return '';
    return trimmed.replace(/\/+$/, '');
  } catch {
    return '';
  }
}

/** Primeira candidata válida; '' se nenhuma. Função pura (testável). */
export function resolveWorkerUrl(candidates) {
  for (const candidate of candidates ?? []) {
    const normalized = normalizeWorkerUrl(candidate);
    if (normalized) return normalized;
  }
  return '';
}

export const WORKER_URL = resolveWorkerUrl([
  import.meta.env?.VITE_WORKER_URL,
  globalThis.__WORKER_URL__,
]);

/** Retorna a URL ou null (nunca lança; o chamador usa fallback estático). */
export function requireWorkerUrl(url = WORKER_URL) {
  if (!url) {
    console.warn('[config] WORKER_URL ausente. Usando fallback estático.');
    return null;
  }
  return url;
}
