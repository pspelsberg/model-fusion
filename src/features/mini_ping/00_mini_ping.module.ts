import { Module } from '@nestjs/common';
import { TypeOrmModule } from '@nestjs/typeorm';
import { MiniPingController } from './00_mini_ping.controller';
import { MiniPingEntity } from './00_mini_ping.entity';
import { MiniPingRepository } from './00_mini_ping.repository';
import { MiniPingService } from './00_mini_ping.service';

@Module({
  imports: [TypeOrmModule.forFeature([MiniPingEntity])],
  controllers: [MiniPingController],
  providers: [MiniPingRepository, MiniPingService],
})
export class MiniPingModule {}
