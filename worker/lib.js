/**
 * Lógica pura do Worker (testável sem runtime Cloudflare).
 *
 * Importante: o `_headers` do Pages NÃO se aplica a respostas de Workers/Functions;
 * por isso os headers de segurança são definidos aqui.
 * Fundamento: OWASP ASVS V16.5.1 (erros genéricos) e V16.5.2 (degradação segura).
 */
export const SECURITY_HEADERS = Object.freeze({
  'X-Content-Type-Options': 'nosniff',
  'X-Frame-Options': 'DENY',
  'Referrer-Policy': 'strict-origin-when-cross-origin',
  'Strict-Transport-Security': 'max-age=31536000; includeSubDomains',
  'Content-Security-Policy': "default-src 'none'; frame-ancestors 'none'",
  'Cache-Control': 'no-store',
});

export function parseAllowedOrigins(value) {
  if (typeof value !== 'string') return new Set();
  return new Set(
    value.split(',').map((item) => item.trim().replace(/\/+$/, '')).filter(Boolean),
  );
}

/** CORS explícito: nunca '*'. Devolve {} se a origem não for permitida. */
export function corsHeaders(origin, allowed) {
  if (typeof origin !== 'string' || !allowed?.has(origin)) return {};
  return {
    'Access-Control-Allow-Origin': origin,
    'Access-Control-Allow-Methods': 'GET, HEAD, OPTIONS',
    'Access-Control-Allow-Headers': 'Content-Type',
    'Access-Control-Max-Age': '86400',
    Vary: 'Origin',
  };
}

export function jsonResponse(body, status = 200, extraHeaders = {}) {
  return new Response(JSON.stringify(body), {
    status,
    headers: {
      'Content-Type': 'application/json; charset=utf-8',
      ...SECURITY_HEADERS,
      ...extraHeaders,
    },
  });
}

/** Resposta genérica de erro: só um id de correlação, nunca stack/mensagem interna. */
export function genericErrorResponse(errorId, extraHeaders = {}) {
  return jsonResponse({ error: 'Algo deu errado.', errorId }, 500, extraHeaders);
}

export async function handleRequest(request, env = {}) {
  const url = new URL(request.url);
  const allowed = parseAllowedOrigins(env?.ALLOWED_ORIGIN);
  const cors = corsHeaders(request.headers.get('Origin'), allowed);

  if (request.method === 'OPTIONS') {
    if (Object.keys(cors).length === 0) return jsonResponse({ error: 'Origem não permitida.' }, 403);
    return new Response(null, { status: 204, headers: { ...SECURITY_HEADERS, ...cors } });
  }

  if (url.pathname === '/api/ping') {
    if (request.method !== 'GET' && request.method !== 'HEAD') {
      return jsonResponse({ error: 'Método não permitido.' }, 405, { ...cors, Allow: 'GET, HEAD, OPTIONS' });
    }
    return jsonResponse({ ok: true, environment: env?.ENVIRONMENT ?? 'unknown' }, 200, cors);
  }

  return jsonResponse({ error: 'Não encontrado.' }, 404, cors);
}
