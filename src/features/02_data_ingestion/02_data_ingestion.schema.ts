import { z } from 'zod';

const TrustLevel = z.enum(['Low', 'Border', 'High']);

export const DataIngestionCreateSchema = z.object({
  name: z.string().trim().min(3).max(100),
  description: z.string().trim().max(500).default(''),
  trustLevel: TrustLevel,
}).strict();

export const DataIngestionUpdateSchema = z.object({
  name: z.string().trim().min(3).max(100).optional(),
  description: z.string().trim().max(500).optional(),
  trustLevel: TrustLevel.optional(),
}).strict().refine((value) => Object.keys(value).length > 0, 'At least one field is required');

export const DataIngestionSchema = z.object({
  id: z.string().uuid(),
  ownerId: z.string().trim().min(1).max(128),
  name: z.string().trim().min(3).max(100),
  description: z.string().trim().max(500),
  trustLevel: TrustLevel,
}).strict();

export type DataIngestion = z.infer<typeof DataIngestionSchema>;
export type DataIngestionCreate = z.infer<typeof DataIngestionCreateSchema>;
export type DataIngestionUpdate = z.infer<typeof DataIngestionUpdateSchema>;
