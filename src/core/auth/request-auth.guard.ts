import { CanActivate, ExecutionContext, Injectable, UnauthorizedException } from '@nestjs/common';
import { createHmac, timingSafeEqual } from 'node:crypto';

type AuthenticatedRequest = { headers?: { authorization?: string }; user?: { id: string } };

type TokenClaims = { sub?: unknown; exp?: unknown };

@Injectable()
export class RequestAuthGuard implements CanActivate {
  canActivate(context: ExecutionContext): boolean {
    const request = context.switchToHttp().getRequest<AuthenticatedRequest>();
    const secret = process.env.AUTH_TOKEN_SECRET;
    const header = request.headers?.authorization ?? '';
    if (!secret || secret.length < 32 || !header.startsWith('Bearer ')) throw new UnauthorizedException();

    const token = header.slice('Bearer '.length);
    const parts = token.split('.');
    if (parts.length !== 3 || parts[0] !== 'MF1') throw new UnauthorizedException();
    const signingInput = `${parts[0]}.${parts[1]}`;
    const expected = createHmac('sha256', secret).update(signingInput).digest();
    let provided: Buffer;
    try {
      provided = Buffer.from(parts[2], 'base64url');
    } catch {
      throw new UnauthorizedException();
    }
    if (provided.length !== expected.length || !timingSafeEqual(provided, expected)) throw new UnauthorizedException();

    let claims: TokenClaims;
    try {
      claims = JSON.parse(Buffer.from(parts[1], 'base64url').toString('utf8')) as TokenClaims;
    } catch {
      throw new UnauthorizedException();
    }
    if (typeof claims.sub !== 'string' || !/^[A-Za-z0-9:_-]{1,128}$/.test(claims.sub) || typeof claims.exp !== 'number' || !Number.isSafeInteger(claims.exp) || claims.exp <= Math.floor(Date.now() / 1000)) {
      throw new UnauthorizedException();
    }
    request.user = { id: claims.sub };
    return true;
  }
}
