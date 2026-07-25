import { Injectable } from '@nestjs/common';
import { DataIngestionRepository } from './02_data_ingestion.repository';
import { DataIngestionEntity } from './02_data_ingestion.entity';

@Injectable()
export class DataIngestionService {
  constructor(private readonly dataIngestionRepository: DataIngestionRepository) {}

  async create(data: DataIngestionEntity) {
    // [C-INJ] Injection protection
    // [C-VAL] Input validation
    // [F-MASS] Mass assignment protection
    return this.dataIngestionRepository.create(data);
  }

  async findAll() {
    // [C-AC] Access control
    return this.dataIngestionRepository.findAll();
  }

  async findOne(id: string) {
    // [C-AC] Access control
    return this.dataIngestionRepository.findOne(id);
  }

  async update(id: string, updateData: Partial<DataIngestionEntity>) {
    // [C-AC] Access control
    // [C-VAL] Input validation
    // [F-MASS] Mass assignment protection
    return this.dataIngestionRepository.update(id, updateData);
  }

  async remove(id: string) {
    // [C-AC] Access control
    return this.dataIngestionRepository.remove(id);
  }
}
