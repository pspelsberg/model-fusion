import { z } from 'zod';

export const DataIngestionSchema = z.object({
  id: z.string().uuid(),
  name: z.string().min(1),
  description: z.string().min(1),
  trustLevel: z.enum(['Low', 'Border', 'High']),
});

export type DataIngestion = z.infer<typeof DataIngestionSchema>;
