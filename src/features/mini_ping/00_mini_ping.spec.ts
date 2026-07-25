import { Test, TestingModule } from '@nestjs/testing';
import { MiniPingService } from './00_mini_ping.service';

describe('MiniPingService', () => {
  let service: MiniPingService;

  beforeEach(async () => {
    const module: TestingModule = await Test.createTestingModule({
      providers: [MiniPingService],
    }).compile();

    service = module.get<MiniPingService>(MiniPingService);
  });

  it('should be defined', () => {
    expect(service).toBeDefined();
  });

  it('should return "pong"', () => {
    expect(service.ping()).toBe('pong');
  });
});
