import { IsString, MinLength, MaxLength, IsOptional } from 'class-validator';

export class DataIngestionDto {
  @IsString()
  @MinLength(3)
  @MaxLength(100)
  name: string;

  @IsString()
  @MaxLength(500)
  @IsOptional()
  description?: string;
}
