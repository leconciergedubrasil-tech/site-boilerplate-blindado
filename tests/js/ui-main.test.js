import test from 'node:test';
import assert from 'node:assert/strict';
import { showGenericError, showSkeleton } from '../../js/error-ui.js';
import { init } from '../../js/main.js';

// DOM mínimo falso: o suficiente para provar que nada usa innerHTML.
function fakeDoc() {
  const make = (tag) => ({
    tag, className: '', textContent: '', children: [], attrs: {},
    ownerDocument: null,
    setAttribute(k, v) { this.attrs[k] = v; },
    appendChild(c) { this.children.push(c); },
    replaceChildren(...c) { this.children = c; },
    set innerHTML(_) { throw new Error('innerHTML proibido'); },
  });
  const doc = { createElement: (t) => { const e = make(t); e.ownerDocument = doc; return e; } };
  const app = make('div');
  app.ownerDocument = doc;
  doc.getElementById = (id) => (id === 'app' ? app : null);
  return { doc, app };
}

const quiet = () => { const o = console.warn; console.warn = () => {}; return () => { console.warn = o; }; };

test('showGenericError usa textContent e role=alert (sem innerHTML)', () => {
  const { app } = fakeDoc();
  assert.equal(showGenericError(app, '<img src=x onerror=alert(1)>'), true);
  const wrapper = app.children[0];
  assert.equal(wrapper.attrs.role, 'alert');
  assert.equal(wrapper.children[0].textContent, '<img src=x onerror=alert(1)>');
});

test('showGenericError/showSkeleton são defensivos', () => {
  assert.equal(showGenericError(null), false);
  assert.equal(showSkeleton(undefined), false);
  const { app } = fakeDoc();
  showSkeleton(app, 5);
  assert.equal(app.children.length, 5);
  showSkeleton(app, 9999);
  assert.equal(app.children.length, 3);
  showGenericError(app, 42);
  assert.equal(app.children[0].children[0].textContent, 'Conteúdo temporariamente indisponível.');
});

test('init: sem #app, sem WORKER_URL e fluxo com fallback', async () => {
  const restore = quiet();
  try {
    assert.equal(await init({ getElementById: () => null }, 'https://w.example.org'), 'no-app');
    const { doc, app } = fakeDoc();
    assert.equal(await init(doc, ''), 'static');
    const original = globalThis.fetch;
    globalThis.fetch = async () => { throw new Error('rede caiu'); };
    try {
      const r = await init(doc, 'https://w.example.org');
      assert.equal(r, 'fallback');
      assert.equal(app.children[0].attrs.role, 'alert');
    } finally { globalThis.fetch = original; }
  } finally { restore(); }
});

test('init: backend saudável limpa o skeleton', async () => {
  const { doc, app } = fakeDoc();
  const original = globalThis.fetch;
  globalThis.fetch = async () => new Response('{"ok":true}', { status: 200 });
  try {
    assert.equal(await init(doc, 'https://w.example.org'), 'ok');
    assert.equal(app.children.length, 0);
  } finally { globalThis.fetch = original; }
});
