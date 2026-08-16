import {
  BadRequestException, Body, Controller, Get, HttpException, HttpStatus, NotFoundException, Param, Post, Req,
  UnauthorizedException, UseGuards,
} from '@nestjs/common';
import { RequestAuthGuard } from '../../core/auth/request-auth.guard';
import { MiniPingService } from './00_mini_ping.service';
import { MiniPingCreateSchema, MiniPingIdSchema } from './00_mini_ping.schema';

type AuthenticatedRequest = { user?: { id?: unknown }; ip?: string };
const requestWindows = new Map<string, number[]>();
const WINDOW_MS = 60_000;
const MAX_REQUESTS = 60;

function isRateLimited(key: string): boolean {
  const now = Date.now();
  const recent = (requestWindows.get(key) ?? []).filter((timestamp) => now - timestamp < WINDOW_MS);
  if (recent.length >= MAX_REQUESTS) return true;
  recent.push(now);
  requestWindows.set(key, recent);
  if (requestWindows.size > 10_000) {
    for (const [candidate, timestamps] of requestWindows) {
      if (!timestamps.length || now - timestamps[timestamps.length - 1] >= WINDOW_MS) requestWindows.delete(candidate);
    }
  }
  return false;
}

@Controller('mini-ping')
@UseGuards(RequestAuthGuard)
export class MiniPingController {
  constructor(private readonly service: MiniPingService) {}

  private enforceRateLimit(request: AuthenticatedRequest): void {
    if (isRateLimited(request.ip ?? 'unknown')) throw new HttpException('Too many requests', HttpStatus.TOO_MANY_REQUESTS);
  }

  private ownerId(req: AuthenticatedRequest): string {
    const id = req.user?.id;
    if (typeof id !== 'string' || id.length < 1 || id.length > 128) throw new UnauthorizedException();
    return id;
  }

  @Get(':id')
  async getMiniPing(@Req() req: AuthenticatedRequest, @Param('id') rawId: string) {
    this.enforceRateLimit(req);
    const id = MiniPingIdSchema.safeParse(rawId);
    if (!id.success) throw new BadRequestException('Invalid id');
    const result = await this.service.getMiniPing(this.ownerId(req), id.data);
    if (!result) throw new NotFoundException();
    return result;
  }

  @Post()
  async createMiniPing(@Req() req: AuthenticatedRequest, @Body() body: unknown) {
    this.enforceRateLimit(req);
    const parsed = MiniPingCreateSchema.safeParse(body);
    if (!parsed.success) throw new BadRequestException('Invalid request body');
    return this.service.createMiniPing(this.ownerId(req), parsed.data);
  }
}

