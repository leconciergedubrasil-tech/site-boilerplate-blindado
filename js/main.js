/**
 * Ponto de entrada. Defensivo: nunca lança, nunca mostra erro técnico.
 * Se houver WORKER_URL, verifica o backend; se falhar, mostra mensagem genérica.
 */
import { requireWorkerUrl } from './config.js';
import { resilientFetch } from './resilient-fetch.js';
import { showGenericError, showSkeleton } from './error-ui.js';

export async function init(doc = globalThis.document, workerUrl = requireWorkerUrl()) {
  const app = doc?.getElementById?.('app');
  if (!app) {
    console.warn('[main] elemento #app não encontrado.');
    return 'no-app';
  }
  if (!workerUrl) return 'static';

  showSkeleton(app);
  try {
    const response = await resilientFetch(`${workerUrl}/api/ping`);
    if (response.headers.get('X-Fallback') === '1' || !response.ok) {
      showGenericError(app);
      return 'fallback';
    }
    app.replaceChildren();
    return 'ok';
  } catch (err) {
    console.warn('[main] falha inesperada:', err?.message);
    showGenericError(app);
    return 'error';
  }
}

if (typeof document !== 'undefined') {
  init();
}
