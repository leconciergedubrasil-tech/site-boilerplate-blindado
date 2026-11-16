/**
 * Fetch com timeout, retry controlado e fallback.
 * Fundamento: OWASP ASVS V16.5.2 — graceful degradation quando recurso externo falha.
 *
 * Regras:
 * - só repete métodos idempotentes (GET/HEAD) e apenas em erro de rede, 5xx, 408 ou 429;
 * - 4xx (exceto 408/429) não é repetido: a resposta é devolvida ao chamador;
 * - ao esgotar as tentativas devolve uma Response 200 com header X-Fallback: 1
 *   e corpo { fallback: true, data: [] }, para a UI nunca quebrar.
 */
const IDEMPOTENT = new Set(['GET', 'HEAD']);
const RETRYABLE_STATUS = new Set([408, 429]);

export function isRetryableStatus(status) {
  return status >= 500 || RETRYABLE_STATUS.has(status);
}

export function fallbackResponse(error) {
  console.warn('[resilient-fetch] Fallback ativado:', error?.message ?? 'erro desconhecido');
  return new Response(JSON.stringify({ fallback: true, data: [] }), {
    status: 200,
    headers: { 'Content-Type': 'application/json', 'X-Fallback': '1' },
  });
}

export async function resilientFetch(url, options = {}, config = {}) {
  if (typeof url !== 'string' || !url) {
    return fallbackResponse(new Error('URL inválida'));
  }
  const {
    timeoutMs = 8000,
    retries = 2,
    backoffMs = 1000,
    fetchImpl = globalThis.fetch,
  } = config;
  const method = String(options.method ?? 'GET').toUpperCase();
  const maxAttempts = IDEMPOTENT.has(method) ? Math.max(0, retries) : 0;
  let lastError = new Error('sem tentativas');

  for (let attempt = 0; attempt <= maxAttempts; attempt++) {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), timeoutMs);
    try {
      const response = await fetchImpl(url, { ...options, signal: controller.signal });
      clearTimeout(timer);
      if (response.ok) return response;
      if (!isRetryableStatus(response.status)) return response;
      lastError = new Error(`HTTP ${response.status}`);
    } catch (err) {
      clearTimeout(timer);
      lastError = err;
    }
    if (attempt < maxAttempts) {
      await new Promise((resolve) => setTimeout(resolve, backoffMs * (attempt + 1)));
    }
  }
  return fallbackResponse(lastError);
}
