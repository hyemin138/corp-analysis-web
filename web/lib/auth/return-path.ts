const allowed = new Set(['/protected/a', '/protected/b', '/protected/c', '/protected/d', '/protected/executive']);
export function safeReturnPath(value: unknown) {
  return typeof value === 'string' && allowed.has(value) ? value : '/protected/executive';
}
