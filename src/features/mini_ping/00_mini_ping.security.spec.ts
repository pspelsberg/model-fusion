import { describe, expect, it } from 'vitest';
import { MiniPingCreateSchema, MiniPingSchema } from './00_mini_ping.schema';

describe('MiniPing boundary security (C-VAL, C-AC, F-MASS)', () => {
  const valid = { name: 'safe ping' };
  const stored = { id: '550e8400-e29b-41d4-a716-446655440000', ownerId: 'user-1', name: 'safe ping' };

  it('rejects unknown and identity properties on create', () => {
    expect(MiniPingCreateSchema.safeParse({ ...valid, id: stored.id, ownerId: stored.ownerId, isAdmin: true }).success).toBe(false);
  });

  it('rejects malformed identifiers and oversized names at the boundary', () => {
    expect(MiniPingSchema.safeParse({ ...stored, id: 'not-an-uuid' }).success).toBe(false);
    expect(MiniPingCreateSchema.safeParse({ name: 'x'.repeat(51) }).success).toBe(false);
  });

  it('trims accepted names before persistence', () => {
    const result = MiniPingCreateSchema.safeParse({ name: '  safe ping  ' });
    expect(result.success).toBe(true);
    if (result.success) expect(result.data.name).toBe('safe ping');
  });
});
