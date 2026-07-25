import { Test, TestingModule } from '@nestjs/testing';
import { DataIngestionService } from './02_data_ingestion.service';
import { DataIngestionRepository } from './02_data_ingestion.repository';
import { DataIngestionEntity } from './02_data_ingestion.entity';

describe('DataIngestionService', () => {
  let service: DataIngestionService;
  let repository: DataIngestionRepository;

  beforeEach(async () => {
    const module: TestingModule = await Test.createTestingModule({
      providers: [
        DataIngestionService,
        {
          provide: DataIngestionRepository,
          useValue: {
            create: jest.fn(),
            findAll: jest.fn(),
            findOne: jest.fn(),
            update: jest.fn(),
            remove: jest.fn(),
          },
        },
      ],
    }).compile();

    service = module.get<DataIngestionService>(DataIngestionService);
    repository = module.get<DataIngestionRepository>(DataIngestionRepository);
  });

  it('should be defined', () => {
    expect(service).toBeDefined();
  });

  it('should create a data ingestion entry', async () => {
    const data: DataIngestionEntity = { id: '1', name: 'Test', description: 'Test', trustLevel: 'Low' };
    await service.create(data);
    expect(repository.create).toHaveBeenCalledWith(data);
  });

  it('should find all data ingestion entries', async () => {
    await service.findAll();
    expect(repository.findAll).toHaveBeenCalled();
  });

  it('should find a single data ingestion entry', async () => {
    await service.findOne('1');
    expect(repository.findOne).toHaveBeenCalledWith('1');
  });

  it('should update a data ingestion entry', async () => {
    const updateData: Partial<DataIngestionEntity> = { name: 'Updated Test' };
    await service.update('1', updateData);
    expect(repository.update).toHaveBeenCalledWith('1', updateData);
  });

  it('should remove a data ingestion entry', async () => {
    await service.remove('1');
    expect(repository.remove).toHaveBeenCalledWith('1');
  });
});
