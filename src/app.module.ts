import { Module } from '@nestjs/common';
import { TypeOrmModule } from '@nestjs/typeorm';
import { DataIngestionModule } from './features/02_data_ingestion/02_data_ingestion.module';

@Module({
  imports: [
    TypeOrmModule.forRoot({
      type: 'postgres',
      host: 'localhost',
      port: 5432,
      username: 'postgres',
      password: 'password',
      database: 'data_ingestion',
      autoLoadEntities: true,
      synchronize: true,
    }),
    DataIngestionModule,
  ],
})
export class AppModule {}
