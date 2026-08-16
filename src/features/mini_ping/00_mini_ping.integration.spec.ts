import { describe, expect, it, vi } from 'vitest';
import { MiniPingController } from './00_mini_ping.controller';

/** Public-seam integration sensor: validates the controller-to-service ownership boundary. */
describe('MiniPing controller integration boundary', () => {
  it('returns the owner-scoped record through the HTTP controller seam', async () => {
    const id = '550e8400-e29b-41d4-a716-446655440000';
    const service = { getMiniPing: vi.fn().mockResolvedValue({ id, ownerId: 'user-1', name: 'safe ping' }) } as any;
    const controller = new MiniPingController(service);
    const result = await controller.getMiniPing({ user: { id: 'user-1' } } as any, id);
    expect(result).toEqual({ id, ownerId: 'user-1', name: 'safe ping' });
    expect(service.getMiniPing).toHaveBeenCalledWith('user-1', id);
  });
});
