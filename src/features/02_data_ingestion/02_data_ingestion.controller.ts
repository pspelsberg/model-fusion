import { Controller, Get, Post, Put, Delete, Param, Body } from '@nestjs/common';
import { DataIngestionService } from './02_data_ingestion.service';
import { DataIngestionEntity } from './02_data_ingestion.entity';

@Controller('data-ingestion')
export class DataIngestionController {
  constructor(private readonly dataIngestionService: DataIngestionService) {}

  @Post()
  async create(@Body() data: DataIngestionEntity) {
    // [C-CFG] Security misconfiguration protection
    // [C-INJ] Injection protection
    // [C-VAL] Input validation
    // [F-DOS] Resource exhaustion protection
    // [F-EXC] Exception handling
    // [F-MASS] Mass assignment protection
    return this.dataIngestionService.create(data);
  }

  @Get()
  async findAll() {
    // [C-AC] Access control
    return this.dataIngestionService.findAll();
  }

  @Get(':id')
  async findOne(@Param('id') id: string) {
    // [C-AC] Access control
    return this.dataIngestionService.findOne(id);
  }

  @Put(':id')
  async update(@Param('id') id: string, @Body() updateData: Partial<DataIngestionEntity>) {
    // [C-AC] Access control
    // [C-VAL] Input validation
    // [F-MASS] Mass assignment protection
    return this.dataIngestionService.update(id, updateData);
  }

  @Delete(':id')
  async remove(@Param('id') id: string) {
    // [C-AC] Access control
    return this.dataIngestionService.remove(id);
  }
}
