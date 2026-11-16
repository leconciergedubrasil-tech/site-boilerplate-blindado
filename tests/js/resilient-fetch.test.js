import test from 'node:test';
import assert from 'node:assert/strict';
import { resilientFetch, isRetryableStatus } from '../../js/resilient-fetch.js';

const quiet = () => {
  const original = console.warn;
  console.warn = () => {};
  return () => { console.warn = original; };
};
const res = (status, body = '{}') => new Response(body, { status });
const cfg = (fetchImpl, extra = {}) => ({ fetchImpl, backoffMs: 1, timeoutMs: 200, ...extra });

test('isRetryableStatus', () => {
  assert.ok(isRetryableStatus(500) && isRetryableStatus(503) && isRetryableStatus(429) && isRetryableStatus(408));
  assert.ok(!isRetryableStatus(200) && !isRetryableStatus(404) && !isRetryableStatus(400));
});

test('devolve resposta ok sem repetir', async () => {
  let calls = 0;
  const r = await resilientFetch('https://a.example.org', {}, cfg(async () => { calls++; return res(200); }));
  assert.equal(r.status, 200);
  assert.equal(calls, 1);
});

test('repete GET em 503 e depois tem sucesso', async () => {
  let calls = 0;
  const r = await resilientFetch('https://a.example.org', {}, cfg(async () => (++calls < 3 ? res(503) : res(200))));
  assert.equal(r.status, 200);
  assert.equal(calls, 3);
});

test('não repete 404', async () => {
  let calls = 0;
  const r = await resilientFetch('https://a.example.org', {}, cfg(async () => { calls++; return res(404); }));
  assert.equal(r.status, 404);
  assert.equal(calls, 1);
});

test('POST nunca é repetido (idempotência) e cai no fallback em erro de rede', async () => {
  const restore = quiet();
  try {
    let calls = 0;
    const r = await resilientFetch('https://a.example.org', { method: 'POST' },
      cfg(async () => { calls++; throw new Error('rede'); }));
    assert.equal(calls, 1);
    assert.equal(r.headers.get('X-Fallback'), '1');
    assert.deepEqual(await r.json(), { fallback: true, data: [] });
  } finally { restore(); }
});

test('esgota tentativas e devolve fallback', async () => {
  const restore = quiet();
  try {
    let calls = 0;
    const r = await resilientFetch('https://a.example.org', {}, cfg(async () => { calls++; return res(500); }, { retries: 2 }));
    assert.equal(calls, 3);
    assert.equal(r.headers.get('X-Fallback'), '1');
  } finally { restore(); }
});

test('timeout aborta a requisição e cai no fallback', async () => {
  const restore = quiet();
  try {
    const slow = (url, { signal }) => new Promise((_, reject) => {
      signal.addEventListener('abort', () => reject(new Error('abortado')));
    });
    const r = await resilientFetch('https://a.example.org', {}, cfg(slow, { timeoutMs: 10, retries: 0 }));
    assert.equal(r.headers.get('X-Fallback'), '1');
  } finally { restore(); }
});

test('URL inválida vira fallback sem lançar', async () => {
  const restore = quiet();
  try {
    for (const bad of ['', null, undefined, 5]) {
      const r = await resilientFetch(bad);
      assert.equal(r.headers.get('X-Fallback'), '1');
    }
  } finally { restore(); }
});
