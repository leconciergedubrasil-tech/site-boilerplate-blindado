/**
 * Troca erro cru por mensagem genérica, sem innerHTML (sem risco de XSS).
 * Fundamento: OWASP ASVS V16.5.1 — nunca expor stack trace ou detalhe interno.
 */
const DEFAULT_MESSAGE = 'Conteúdo temporariamente indisponível.';

function documentOf(container) {
  return container?.ownerDocument ?? globalThis.document ?? null;
}

export function showGenericError(container, message = DEFAULT_MESSAGE) {
  const doc = documentOf(container);
  if (!container || !doc) return false;
  const wrapper = doc.createElement('div');
  wrapper.className = 'error-state';
  wrapper.setAttribute('role', 'alert');
  const paragraph = doc.createElement('p');
  paragraph.textContent = typeof message === 'string' && message ? message : DEFAULT_MESSAGE;
  wrapper.appendChild(paragraph);
  container.replaceChildren(wrapper);
  return true;
}

export function showSkeleton(container, lines = 3) {
  const doc = documentOf(container);
  if (!container || !doc) return false;
  const count = Number.isInteger(lines) && lines > 0 && lines <= 20 ? lines : 3;
  const nodes = [];
  for (let i = 0; i < count; i++) {
    const line = doc.createElement('div');
    line.className = 'skeleton-line';
    line.setAttribute('aria-hidden', 'true');
    nodes.push(line);
  }
  container.replaceChildren(...nodes);
  return true;
}
