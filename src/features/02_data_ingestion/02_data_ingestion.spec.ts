import { describe, it, expect, beforeEach, vi } from 'vitest';
import { DataIngestionService } from './02_data_ingestion.service';
import type { DataIngestionRepository } from './02_data_ingestion.repository';
import type { DataIngestionCreate } from './02_data_ingestion.schema';

describe('DataIngestionService', () => {
  let service: DataIngestionService;
  let repository: DataIngestionRepository;
  const ownerId = 'user-1';
  const data: DataIngestionCreate = { name: 'Test', description: 'Test', trustLevel: 'Low' };

  beforeEach(() => {
    repository = { create: vi.fn(), findAll: vi.fn(), findOne: vi.fn(), update: vi.fn(), remove: vi.fn() } as unknown as DataIngestionRepository;
    service = new DataIngestionService(repository);
  });

  it('should be defined', () => expect(service).toBeDefined());
  it('scopes creation to the authenticated owner', async () => { await service.create(ownerId, data); expect(repository.create).toHaveBeenCalledWith(ownerId, data); });
  it('scopes reads to the authenticated owner', async () => { await service.findAll(ownerId); await service.findOne(ownerId, 'id'); expect(repository.findAll).toHaveBeenCalledWith(ownerId); expect(repository.findOne).toHaveBeenCalledWith(ownerId, 'id'); });
  it('scopes updates and deletes to the authenticated owner', async () => { const update = { name: 'Updated Test' }; await service.update(ownerId, 'id', update); await service.remove(ownerId, 'id'); expect(repository.update).toHaveBeenCalledWith(ownerId, 'id', update); expect(repository.remove).toHaveBeenCalledWith(ownerId, 'id'); });
});
