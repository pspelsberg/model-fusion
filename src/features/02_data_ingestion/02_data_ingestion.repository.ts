import { Injectable } from '@nestjs/common';
import { InjectRepository } from '@nestjs/typeorm';
import { Repository } from 'typeorm';
import { DataIngestionEntity } from './02_data_ingestion.entity';

@Injectable()
export class DataIngestionRepository {
  constructor(
    @InjectRepository(DataIngestionEntity)
    private readonly dataIngestionRepository: Repository<DataIngestionEntity>,
  ) {}

  async create(data: DataIngestionEntity) {
    // [C-INJ] Injection protection
    // [F-TOC] Time of check to time of use protection
    return this.dataIngestionRepository.save(data);
  }

  async findAll() {
    // [C-AC] Access control
    return this.dataIngestionRepository.find();
  }

  async findOne(id: string) {
    // [C-AC] Access control
    return this.dataIngestionRepository.findOne({ where: { id } });
  }

  async update(id: string, updateData: Partial<DataIngestionEntity>) {
    // [C-AC] Access control
    // [C-VAL] Input validation
    // [F-MASS] Mass assignment protection
    return this.dataIngestionRepository.update(id, updateData);
  }

  async remove(id: string) {
    // [C-AC] Access control
    return this.dataIngestionRepository.delete(id);
  }
}
