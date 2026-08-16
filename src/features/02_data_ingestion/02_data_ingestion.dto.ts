import { z } from 'zod';
import { DataIngestionCreateSchema, DataIngestionUpdateSchema } from './02_data_ingestion.schema';

/** Public DTOs are strict runtime schemas; entity fields (id/ownerId) never come from clients. */
export const DataIngestionDto = DataIngestionCreateSchema;
export const DataIngestionUpdateDto = DataIngestionUpdateSchema;
export type DataIngestionDto = z.infer<typeof DataIngestionCreateSchema>;
export type DataIngestionUpdateDto = z.infer<typeof DataIngestionUpdateSchema>;
