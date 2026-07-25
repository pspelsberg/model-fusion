import { Entity, PrimaryGeneratedColumn, Column } from 'typeorm';

@Entity()
export class DataIngestionEntity {
  @PrimaryGeneratedColumn()
  id: string;

  @Column()
  name: string;

  @Column()
  description: string;

  @Column()
  trustLevel: string;
}
