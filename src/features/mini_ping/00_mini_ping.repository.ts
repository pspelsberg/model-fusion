import { Injectable } from '@nestjs/common';
import { InjectRepository } from '@nestjs/typeorm';
import { Repository } from 'typeorm';
import { MiniPingEntity } from './00_mini_ping.entity';
import type { MiniPingCreate } from './00_mini_ping.schema';

@Injectable()
export class MiniPingRepository {
  constructor(@InjectRepository(MiniPingEntity) private readonly repository: Repository<MiniPingEntity>) {}

  findById(ownerId: string, id: string): Promise<MiniPingEntity | null> {
    return this.repository.findOne({ where: { id, ownerId } });
  }

  save(ownerId: string, data: MiniPingCreate): Promise<MiniPingEntity> {
    return this.repository.save(this.repository.create({ ownerId, ...data }));
  }
}
