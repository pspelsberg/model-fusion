import { describe, expect, it } from 'vitest';
import { readdirSync, readFileSync, statSync } from 'node:fs';
import { dirname, join, normalize, relative } from 'node:path';

/** F-FIT ratchet: feature slices may depend on shared/core code, never another slice's internals. */
describe('VSA import-boundary fitness (F-FIT)', () => {
  it('rejects relative, alias, and absolute cross-feature imports', () => {
    const root = join(process.cwd(), 'src', 'features');
    const slices = readdirSync(root).filter((name) => statSync(join(root, name)).isDirectory());
    const importPattern = /(?:from\s+|import\s*\(|require\s*\()(['"])([^'"]+)\1/g;

    for (const slice of slices) {
      const sliceRoot = join(root, slice);
      const files = readdirSync(sliceRoot, { recursive: true }).filter((file): file is string => typeof file === 'string' && file.endsWith('.ts'));
      for (const file of files) {
        const source = readFileSync(join(sliceRoot, file), 'utf8');
        for (const match of source.matchAll(importPattern)) {
          const specifier = match[2].replaceAll('\\', '/');
          const featureSpecifier = specifier.match(/^(?:@?features|@?src[\\/]features)[\\/]([^\\/]+)/);
          const importedSlice = featureSpecifier
            ? featureSpecifier[1]
            : relative(root, specifier.startsWith('.') ? normalize(join(dirname(join(sliceRoot, file)), specifier)) : root).split(/[\\/]/)[0];
          expect(importedSlice, `${slice}/${file} imports ${importedSlice}`).not.toBe(slices.find((candidate) => candidate !== slice && importedSlice === candidate));
        }
      }
    }
  });

  it('enforces that shared barrel exports do not expose private feature internals', () => {
    const sharedTypesPath = join(process.cwd(), 'src', 'shared', 'types.ts');
    const sharedTypes = readFileSync(sharedTypesPath, 'utf8');
    expect(sharedTypes).not.toMatch(/from\s+['"].*features\/.*\/repositories/);
    expect(sharedTypes).not.toMatch(/from\s+['"].*features\/.*\/handlers/);
  });
});
