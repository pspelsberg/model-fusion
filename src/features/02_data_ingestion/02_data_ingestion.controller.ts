import {
  BadRequestException, Body, Controller, Delete, Get, HttpException, HttpStatus, Param, Post, Put, Req,
  UnauthorizedException, UseGuards,
} from '@nestjs/common';
import { DataIngestionService } from './02_data_ingestion.service';
import { DataIngestionCreateSchema, DataIngestionUpdateSchema } from './02_data_ingestion.schema';
import { RequestAuthGuard } from '../../core/auth/request-auth.guard';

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

@Controller('data-ingestion')
@UseGuards(RequestAuthGuard)
export class DataIngestionController {
  constructor(private readonly dataIngestionService: DataIngestionService) {}

  private enforceRateLimit(request: AuthenticatedRequest): void {
    if (isRateLimited(request.ip ?? 'unknown')) throw new HttpException('Too many requests', HttpStatus.TOO_MANY_REQUESTS);
  }

  private ownerId(request: AuthenticatedRequest): string {
    const id = request.user?.id;
    if (typeof id !== 'string' || id.length < 1 || id.length > 128) throw new UnauthorizedException();
    return id;
  }

  private parseId(id: string): string {
    if (!/^[0-9a-f]{8}-[0-9a-f]{4}-[1-5][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i.test(id)) {
      throw new BadRequestException('Invalid id');
    }
    return id;
  }

  @Post()
  create(@Req() req: AuthenticatedRequest, @Body() body: unknown) {
    this.enforceRateLimit(req);
    const parsed = DataIngestionCreateSchema.safeParse(body);
    if (!parsed.success) throw new BadRequestException('Invalid data ingestion payload');
    return this.dataIngestionService.create(this.ownerId(req), parsed.data);
  }

  @Get()
  findAll(@Req() req: AuthenticatedRequest) {
    this.enforceRateLimit(req);
    return this.dataIngestionService.findAll(this.ownerId(req));
  }

  @Get(':id')
  findOne(@Req() req: AuthenticatedRequest, @Param('id') id: string) {
    this.enforceRateLimit(req);
    return this.dataIngestionService.findOne(this.ownerId(req), this.parseId(id));
  }

  @Put(':id')
  update(@Req() req: AuthenticatedRequest, @Param('id') id: string, @Body() body: unknown) {
    this.enforceRateLimit(req);
    const parsed = DataIngestionUpdateSchema.safeParse(body);
    if (!parsed.success) throw new BadRequestException('Invalid update payload');
    return this.dataIngestionService.update(this.ownerId(req), this.parseId(id), parsed.data);
  }

  @Delete(':id')
  remove(@Req() req: AuthenticatedRequest, @Param('id') id: string) {
    this.enforceRateLimit(req);
    return this.dataIngestionService.remove(this.ownerId(req), this.parseId(id));
  }
}
