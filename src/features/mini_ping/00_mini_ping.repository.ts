import { Repository, getRepository } from 'typeorm';
import { MiniPingEntity } from './00_mini_ping.entity';

export class MiniPingRepository {
  private repository: Repository<MiniPingEntity>;

  constructor() {
    this.repository = getRepository(MiniPingEntity);
  }

  async findById(id: string): Promise<MiniPingEntity | undefined> {
    // [C-INJ]: Prevent SQL injection by using TypeORM's query builder
    return this.repository.findOne(id);
  }

  async save(entity: MiniPingEntity): Promise<MiniPingEntity> {
    // [C-INJ]: Prevent SQL injection by using TypeORM's query builder
    return this.repository.save(entity);
  }
}
