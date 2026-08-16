import { Injectable } from '@nestjs/common';
import { MiniPingRepository } from './00_mini_ping.repository';
import type { MiniPingCreate } from './00_mini_ping.schema';
import type { MiniPingEntity } from './00_mini_ping.entity';

@Injectable()
export class MiniPingService {
  constructor(private readonly repository: MiniPingRepository) {}

  ping(): string {
    return 'pong';
  }

  getMiniPing(ownerId: string, id: string): Promise<MiniPingEntity | null> {
    return this.repository.findById(ownerId, id);
  }

  createMiniPing(ownerId: string, data: MiniPingCreate): Promise<MiniPingEntity> {
    return this.repository.save(ownerId, data);
  }
}
