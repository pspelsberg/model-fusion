import { describe, expect, it } from 'vitest';
import { DataIngestionSchema } from './02_data_ingestion.schema';

describe('Data ingestion boundary security (C-VAL, C-INJ, F-MASS)', () => {
  const valid = {
    id: '550e8400-e29b-41d4-a716-446655440000',
    ownerId: 'user-1',
    name: 'safe ingestion',
    description: 'safe description',
    trustLevel: 'Low' as const,
  };

  it('rejects unknown properties rather than allowing mass assignment', () => {
    expect(DataIngestionSchema.safeParse({ ...valid, trustLevelOverride: 'High' }).success).toBe(false);
  });

  it('constrains trust levels to the approved values', () => {
    expect(DataIngestionSchema.safeParse({ ...valid, trustLevel: 'Admin' }).success).toBe(false);
  });
});
