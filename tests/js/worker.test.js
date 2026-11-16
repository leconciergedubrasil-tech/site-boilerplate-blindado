import test from 'node:test';
import assert from 'node:assert/strict';
import { parseAllowedOrigins, corsHeaders, handleRequest, genericErrorResponse, SECURITY_HEADERS } from '../../worker/lib.js';
import worker from '../../worker/index.js';

const ENV = { ALLOWED_ORIGIN: 'https://site.example.org, https://b.example.org/', ENVIRONMENT: 'test' };
const req = (path, init = {}) => new Request(`https://w.example.org${path}`, init);

test('parseAllowedOrigins normaliza e tolera lixo', () => {
  assert.deepEqual([...parseAllowedOrigins(ENV.ALLOWED_ORIGIN)], ['https://site.example.org', 'https://b.example.org']);
  assert.equal(parseAllowedOrigins(undefined).size, 0);
});

test('CORS: só origem listada, nunca *', () => {
  const allowed = parseAllowedOrigins(ENV.ALLOWED_ORIGIN);
  assert.equal(corsHeaders('https://site.example.org', allowed)['Access-Control-Allow-Origin'], 'https://site.example.org');
  assert.deepEqual(corsHeaders('https://evil.example.org', allowed), {});
  assert.deepEqual(corsHeaders(null, allowed), {});
  assert.deepEqual(corsHeaders('*', allowed), {});
});

test('GET /api/ping traz headers de segurança e CORS', async () => {
  const r = await handleRequest(req('/api/ping', { headers: { Origin: 'https://site.example.org' } }), ENV);
  assert.equal(r.status, 200);
  assert.equal(r.headers.get('Access-Control-Allow-Origin'), 'https://site.example.org');
  for (const k of Object.keys(SECURITY_HEADERS)) assert.ok(r.headers.get(k), k);
  assert.deepEqual(await r.json(), { ok: true, environment: 'test' });
});

test('origem não permitida não recebe CORS; preflight é 403', async () => {
  const r = await handleRequest(req('/api/ping', { headers: { Origin: 'https://evil.example.org' } }), ENV);
  assert.equal(r.headers.get('Access-Control-Allow-Origin'), null);
  const pre = await handleRequest(req('/api/ping', { method: 'OPTIONS', headers: { Origin: 'https://evil.example.org' } }), ENV);
  assert.equal(pre.status, 403);
  const ok = await handleRequest(req('/api/ping', { method: 'OPTIONS', headers: { Origin: 'https://site.example.org' } }), ENV);
  assert.equal(ok.status, 204);
});

test('404 e 405 são genéricos', async () => {
  assert.equal((await handleRequest(req('/nada'), ENV)).status, 404);
  const r = await handleRequest(req('/api/ping', { method: 'POST' }), ENV);
  assert.equal(r.status, 405);
  assert.equal(r.headers.get('Allow'), 'GET, HEAD, OPTIONS');
});

test('erro inesperado vira resposta genérica com errorId, sem vazar detalhe', async () => {
  const original = console.error;
  console.error = () => {};
  try {
    globalThis.crypto ??= (await import('node:crypto')).webcrypto;
    const boom = { get url() { throw new Error('SEGREDO-INTERNO'); }, headers: new Headers(), method: 'GET' };
    const r = await worker.fetch(boom, ENV);
    assert.equal(r.status, 500);
    const text = await r.text();
    assert.ok(!text.includes('SEGREDO-INTERNO'));
    assert.ok(JSON.parse(text).errorId);
  } finally { console.error = original; }
});

test('genericErrorResponse', async () => {
  const r = genericErrorResponse('abc');
  assert.equal(r.status, 500);
  assert.deepEqual(await r.json(), { error: 'Algo deu errado.', errorId: 'abc' });
});
