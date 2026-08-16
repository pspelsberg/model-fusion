import { MigrationInterface, QueryRunner, Table } from 'typeorm';

const ingestionTable = 'data_ingestion_entity';
const miniPingTable = 'mini_ping_entity';

export class DataIngestionOwnership1710000000000 implements MigrationInterface {
  async up(queryRunner: QueryRunner): Promise<void> {
    await queryRunner.query('CREATE EXTENSION IF NOT EXISTS pgcrypto');
    const existing = await queryRunner.getTable(ingestionTable);
    if (!existing) {
      await queryRunner.createTable(this.ingestionDefinition(), true);
    } else if (existing.columns.some((column) => column.name === 'id' && column.type === 'uuid') && existing.columns.some((column) => column.name === 'ownerId')) {
      // The target schema is already present; no destructive operation is needed.
    } else {
      const columns = new Set(existing.columns.map((column) => column.name));
      const name = columns.has('name') ? `COALESCE("name", '')` : "''";
      const description = columns.has('description') ? `COALESCE("description", '')` : "''";
      const trustLevel = columns.has('trustLevel')
        ? `CASE WHEN "trustLevel" IN ('Low', 'Border', 'High') THEN "trustLevel" ELSE 'Low' END`
        : `'Low'`;
      const temporary = `${ingestionTable}_v2`;
      await queryRunner.createTable(this.ingestionDefinition(temporary), true);
      await queryRunner.query(`INSERT INTO "${temporary}" ("id", "ownerId", "name", "description", "trustLevel") SELECT gen_random_uuid(), 'migration-unassigned', ${name}, ${description}, ${trustLevel} FROM "${ingestionTable}"`);
      await queryRunner.dropTable(existing, true);
      await queryRunner.renameTable(temporary, ingestionTable);
    }

    if (!(await queryRunner.hasTable(miniPingTable))) {
      await queryRunner.createTable(new Table({
        name: miniPingTable,
        columns: [
          { name: 'id', type: 'uuid', isPrimary: true, generationStrategy: 'uuid', isGenerated: true, default: 'gen_random_uuid()' },
          { name: 'ownerId', type: 'varchar', length: '128' },
          { name: 'name', type: 'varchar', length: '50' },
        ],
      }), true);
    }
  }

  async down(queryRunner: QueryRunner): Promise<void> {
    await queryRunner.dropTable(miniPingTable, true);
    await queryRunner.dropTable(ingestionTable, true);
  }

  private ingestionDefinition(name = ingestionTable): Table {
    return new Table({
      name,
      columns: [
        { name: 'id', type: 'uuid', isPrimary: true, generationStrategy: 'uuid', isGenerated: true, default: 'gen_random_uuid()' },
        { name: 'ownerId', type: 'varchar', length: '128' },
        { name: 'name', type: 'varchar', length: '100' },
        { name: 'description', type: 'varchar', length: '500' },
        { name: 'trustLevel', type: 'varchar', length: '10' },
      ],
    });
  }
}
