import { Injectable } from '@nestjs/common';
import type { DataIngestionRepository } from './02_data_ingestion.repository';
import type { DataIngestionCreate, DataIngestionUpdate } from './02_data_ingestion.schema';

@Injectable()
export class DataIngestionService {
  constructor(private readonly dataIngestionRepository: DataIngestionRepository) {}

  create(ownerId: string, data: DataIngestionCreate) { return this.dataIngestionRepository.create(ownerId, data); }
  findAll(ownerId: string) { return this.dataIngestionRepository.findAll(ownerId); }
  findOne(ownerId: string, id: string) { return this.dataIngestionRepository.findOne(ownerId, id); }
  update(ownerId: string, id: string, updateData: DataIngestionUpdate) { return this.dataIngestionRepository.update(ownerId, id, updateData); }
  remove(ownerId: string, id: string) { return this.dataIngestionRepository.remove(ownerId, id); }
}
