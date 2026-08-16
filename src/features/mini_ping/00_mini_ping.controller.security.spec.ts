import { describe, expect, it, vi } from 'vitest';
import { MiniPingController } from './00_mini_ping.controller';

const id = '550e8400-e29b-41d4-a716-446655440000';
const request = { user: { id: 'user-1' } } as any;

describe('MiniPing controller boundary (C-VAL, C-AC, F-MASS)', () => {
  it('rejects identity fields before invoking the service', async () => {
    const service = { createMiniPing: vi.fn() } as any;
    const controller = new MiniPingController(service);
    await expect(controller.createMiniPing(request, { name: 'safe', id, ownerId: 'other' })).rejects.toThrow();
    expect(service.createMiniPing).not.toHaveBeenCalled();
  });

  it('scopes lookup to the authenticated owner', async () => {
    const service = { getMiniPing: vi.fn().mockResolvedValue({ id, ownerId: 'user-1', name: 'safe' }) } as any;
    const controller = new MiniPingController(service);
    await controller.getMiniPing(request, id);
    expect(service.getMiniPing).toHaveBeenCalledWith('user-1', id);
  });
});
