import { z } from 'zod';

export const envSchema = z.object({
  NODE_ENV: z.enum(['development', 'test', 'production']).default('development'),
  PORT: z.coerce.number().int().min(1).max(65535).default(8000),
  DATABASE_URL: z.string().url().optional(),
  DB_HOST: z.string().default('localhost'),
  DB_PORT: z.coerce.number().int().min(1).max(65535).default(5432),
  DB_USERNAME: z.string().optional(),
  DB_PASSWORD: z.string().optional(),
  DB_NAME: z.string().default('data_ingestion'),
  REDIS_URL: z.string().url().optional(),
  AUTH_TOKEN_SECRET: z.string().min(32).optional(),
});

export const env = envSchema.superRefine((value, ctx) => {
  if (value.NODE_ENV === 'production' && !value.DATABASE_URL && (!value.DB_USERNAME || !value.DB_PASSWORD)) {
    ctx.addIssue({ code: z.ZodIssueCode.custom, path: ['DB_PASSWORD'], message: 'Production database credentials are required' });
  }
  if (value.NODE_ENV === 'production' && !value.AUTH_TOKEN_SECRET) {
    ctx.addIssue({ code: z.ZodIssueCode.custom, path: ['AUTH_TOKEN_SECRET'], message: 'Production authentication secret is required' });
  }
}).parse(process.env);
