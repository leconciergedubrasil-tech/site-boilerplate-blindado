import test from 'node:test';
import assert from 'node:assert/strict';
import { normalizeWorkerUrl, resolveWorkerUrl, requireWorkerUrl } from '../../js/config.js';

test('normalizeWorkerUrl aceita só https e remove barra final', () => {
  assert.equal(normalizeWorkerUrl('https://w.example.org/'), 'https://w.example.org');
  assert.equal(normalizeWorkerUrl('  https://w.example.org  '), 'https://w.example.org');
});

test('normalizeWorkerUrl rejeita valores inseguros ou inválidos', () => {
  for (const bad of ['', '   ', 'ftp://x.org', 'javascript:alert(1)', 'nao-e-url', null, undefined, 42]) {
    assert.equal(normalizeWorkerUrl(bad), '');
  }
  assert.equal(normalizeWorkerUrl('http' + '://w.example.org'), '');
});

test('resolveWorkerUrl pega a primeira candidata válida', () => {
  assert.equal(resolveWorkerUrl([undefined, 'lixo', 'https://a.example.org']), 'https://a.example.org');
  assert.equal(resolveWorkerUrl([]), '');
  assert.equal(resolveWorkerUrl(undefined), '');
});

test('requireWorkerUrl devolve null sem lançar', () => {
  const original = console.warn;
  console.warn = () => {};
  try {
    assert.equal(requireWorkerUrl(''), null);
    assert.equal(requireWorkerUrl('https://a.example.org'), 'https://a.example.org');
  } finally {
    console.warn = original;
  }
});
