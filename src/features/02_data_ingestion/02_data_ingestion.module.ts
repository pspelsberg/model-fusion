import { Module } from '@nestjs/common';
import { TypeOrmModule } from '@nestjs/typeorm';
import { DataIngestionEntity } from './02_data_ingestion.entity';
import { DataIngestionService } from './02_data_ingestion.service';
import { DataIngestionRepository } from './02_data_ingestion.repository';
import { DataIngestionController } from './02_data_ingestion.controller';

@Module({
  imports: [TypeOrmModule.forFeature([DataIngestionEntity])],
  controllers: [DataIngestionController],
  providers: [DataIngestionService, DataIngestionRepository],
})
export class DataIngestionModule {}
