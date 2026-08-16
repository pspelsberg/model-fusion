import { z } from 'zod';

export const MiniPingCreateSchema = z.object({
  name: z.string().trim().min(3).max(50),
}).strict();

export const MiniPingIdSchema = z.string().uuid();

export const MiniPingSchema = z.object({
  id: z.string().uuid(),
  ownerId: z.string().trim().min(1).max(128),
  name: z.string().trim().min(3).max(50),
}).strict();

export type MiniPingCreate = z.infer<typeof MiniPingCreateSchema>;
export type MiniPing = z.infer<typeof MiniPingSchema>;
