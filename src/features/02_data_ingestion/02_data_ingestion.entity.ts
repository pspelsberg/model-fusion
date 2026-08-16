import { Entity, PrimaryGeneratedColumn, Column } from 'typeorm';

@Entity()
export class DataIngestionEntity {
  @PrimaryGeneratedColumn('uuid')
  id!: string;

  @Column({ type: 'varchar', length: 128 })
  ownerId!: string;

  @Column({ type: 'varchar', length: 100 })
  name!: string;

  @Column({ type: 'varchar', length: 500 })
  description!: string;

  @Column({ type: 'varchar', length: 10 })
  trustLevel!: 'Low' | 'Border' | 'High';
}
