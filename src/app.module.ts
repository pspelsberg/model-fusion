import { Module } from '@nestjs/common';
import { TypeOrmModule } from '@nestjs/typeorm';
import { DataIngestionModule } from './features/02_data_ingestion/02_data_ingestion.module';
import { MiniPingModule } from './features/mini_ping/00_mini_ping.module';
import { env } from './shared/env';
import { DataIngestionOwnership1710000000000 } from './migrations/1710000000000-DataIngestionOwnership';

const databaseOptions = env.DATABASE_URL
  ? { url: env.DATABASE_URL }
  : {
      host: env.DB_HOST,
      port: env.DB_PORT,
      username: env.DB_USERNAME,
      password: env.DB_PASSWORD,
      database: env.DB_NAME,
    };

@Module({
  imports: [
    TypeOrmModule.forRoot({
      type: 'postgres',
      ...databaseOptions,
      autoLoadEntities: true,
      migrations: [DataIngestionOwnership1710000000000],
      migrationsRun: env.NODE_ENV !== 'test',
      // Schema synchronization is unsafe in production; use migrations there.
      synchronize: false,
    }),
    DataIngestionModule,
    MiniPingModule,
  ],
})
export class AppModule {}
