import { beforeEach, describe, expect, it, vi } from 'vitest';
import { MiniPingService } from './00_mini_ping.service';
import type { MiniPingRepository } from './00_mini_ping.repository';

describe('MiniPingService', () => {
  let service: MiniPingService;
  beforeEach(() => {
    service = new MiniPingService({
      findById: vi.fn(),
      save: vi.fn(),
    } as unknown as MiniPingRepository);
  });

  it('should be defined', () => expect(service).toBeDefined());
  it('should return "pong"', () => expect(service.ping()).toBe('pong'));
});
