/**
 * Fetch com timeout, retry e fallback.
 * Fundamento: OWASP ASVS V16.5.2 — graceful degradation quando recurso externo falha.
 */
export async function resilientFetch(url, options = {}, { timeoutMs = 8000, retries = 2 } = {}) {
  for (let attempt = 0; attempt <= retries; attempt++) {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), timeoutMs);
    try {
      const response = await fetch(url, { ...options, signal: controller.signal });
      clearTimeout(timer);
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      return response;
    } catch (err) {
      clearTimeout(timer);
      if (attempt === retries) {
        return fallbackResponse(err);
      }
      await new Promise(r => setTimeout(r, 1000 * (attempt + 1)));
    }
  }
}

function fallbackResponse(error) {
  console.warn('[resilient-fetch] Fallback ativado:', error.message);
  return new Response(JSON.stringify({ fallback: true, data: [] }), {
    status: 200,
    headers: { 'Content-Type': 'application/json' }
  });
}
