import { Injectable } from '@nestjs/common';
import { InjectRepository } from '@nestjs/typeorm';
import { Repository } from 'typeorm';
import { DataIngestionEntity } from './02_data_ingestion.entity';
import type { DataIngestionCreate, DataIngestionUpdate } from './02_data_ingestion.schema';

@Injectable()
export class DataIngestionRepository {
  constructor(
    @InjectRepository(DataIngestionEntity)
    private readonly dataIngestionRepository: Repository<DataIngestionEntity>,
  ) {}

  async create(ownerId: string, data: DataIngestionCreate) {
    return this.dataIngestionRepository.save(this.dataIngestionRepository.create({ ...data, ownerId }));
  }

  async findAll(ownerId: string) {
    return this.dataIngestionRepository.find({ where: { ownerId } });
  }

  async findOne(ownerId: string, id: string) {
    return this.dataIngestionRepository.findOne({ where: { id, ownerId } });
  }

  async update(ownerId: string, id: string, updateData: DataIngestionUpdate) {
    // Ownership is part of the atomic UPDATE predicate (C-AC/F-TOC).
    return this.dataIngestionRepository.update({ id, ownerId }, updateData);
  }

  async remove(ownerId: string, id: string) {
    return this.dataIngestionRepository.delete({ id, ownerId });
  }
}
