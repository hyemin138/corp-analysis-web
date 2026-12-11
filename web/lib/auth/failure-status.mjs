/** @param {{status?: number, code?: string}} error */
export function authFailureStatus(error) {
  if (error.status === 429) return 429;
  if (['bad_jwt','session_not_found','refresh_token_not_found'].includes(error.code ?? '') || [400,401].includes(error.status ?? 0)) return 401;
  return error.status === 403 ? 403 : 503;
}
