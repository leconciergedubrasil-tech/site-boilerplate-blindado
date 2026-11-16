/**
 * Entrada do Cloudflare Worker. Handler global: qualquer exceção vira uma
 * resposta genérica com errorId; o detalhe fica apenas no log do Worker.
 */
import { genericErrorResponse, handleRequest } from './lib.js';

export default {
  async fetch(request, env) {
    try {
      return await handleRequest(request, env);
    } catch (err) {
      const errorId = crypto.randomUUID();
      console.error('[worker] erro não tratado', errorId, err?.message);
      return genericErrorResponse(errorId);
    }
  },
};
