import { createHmac } from 'node:crypto';
import { describe, expect, it, beforeEach } from 'vitest';
import { RequestAuthGuard } from './request-auth.guard';

const secret = 'a'.repeat(32);
function token(sub = 'user-1', exp = Math.floor(Date.now() / 1000) + 60): string {
  const payload = Buffer.from(JSON.stringify({ sub, exp })).toString('base64url');
  const input = `MF1.${payload}`;
  const signature = createHmac('sha256', secret).update(input).digest('base64url');
  return `${input}.${signature}`;
}
function context(request: any): any {
  return { switchToHttp: () => ({ getRequest: () => request }) };
}

describe('RequestAuthGuard (C-AUTH, C-AC, F-CRY)', () => {
  beforeEach(() => { process.env.AUTH_TOKEN_SECRET = secret; });

  it('accepts a valid signed, unexpired token and attaches its subject', () => {
    const request: any = { headers: { authorization: `Bearer ${token()}` } };
    expect(new RequestAuthGuard().canActivate(context(request))).toBe(true);
    expect(request.user).toEqual({ id: 'user-1' });
  });

  it('rejects tampered tokens and expired tokens', () => {
    const guard = new RequestAuthGuard();
    expect(() => guard.canActivate(context({ headers: { authorization: `Bearer ${token().slice(0, -5)}XXXXX` } }))).toThrow();
    expect(() => guard.canActivate(context({ headers: { authorization: `Bearer ${token('user-1', 1)}` } }))).toThrow();
  });
});
