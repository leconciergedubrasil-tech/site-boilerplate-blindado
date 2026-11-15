/**
 * Troca erro cru por mensagem genérica.
 * Fundamento: OWASP ASVS V16.5.1 — nunca expor stack trace ou detalhe interno.
 */
export function showGenericError(container, fallbackMessage = 'Conteúdo temporariamente indisponível.') {
  if (!container) return;
  container.innerHTML = `
    <div class="error-state" role="alert">
      <p>${fallbackMessage}</p>
    </div>
  `;
}

export function showSkeleton(container, lines = 3) {
  if (!container) return;
  container.innerHTML = Array.from({ length: lines })
    .map(() => '<div class="skeleton-line" aria-hidden="true"></div>')
    .join('');
}
