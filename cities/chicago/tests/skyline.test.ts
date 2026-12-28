import { describe, expect, it } from 'vitest';
import { existsSync, readFileSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { gunzipSync } from 'node:zlib';
import { tilesCity, tilesDir } from '../../../server/src/core/load.ts';
import { CITY } from '../../../shared/city.ts';
import { decodeTile } from '../../../web/src/engine/codec.ts';

const city = tilesDir();
/** The drawn heights, in metres, of every record in building tile (tx, ty) that carries this name; [] when none does. */
function heights(tx: number, ty: number, name: string): number[] {
  const z = gunzipSync(readFileSync(`${city}/b/${tx}_${ty}.bin.gz`));
  const { head, s } = decodeTile(z.buffer.slice(z.byteOffset, z.byteOffset + z.byteLength) as ArrayBuffer);
  const k = (head.names as string[]).indexOf(name), out: number[] = [];
  // info: seven values a building, x0 n0 x1 n1 base top name, lengths in quarter metres; name 0 means it has none
  if (k > 0) for (let i = 0; i < s.info.length; i += 7) if (s.info[i + 6] === k) out.push((s.info[i + 5] - s.info[i + 4]) / 4);
  return out;
}

// only when tiles are installed, and only if they are Chicago's
describe.skipIf(!existsSync(city + '/meta.json') || tilesCity() !== CITY.id)('the baked skyline', () => {
  it('stands Two Prudential Plaza at its recorded 303 m', () => {
    const h = heights(0, 0, 'Two Prudential Plaza');
    expect(h.length).toBeGreaterThan(0);
    expect(Math.max(...h)).toBeCloseTo(303, 0);
  });
});

const root = fileURLToPath(new URL('../../../', import.meta.url)), python = root + '.geo/venv-world/bin/python';
// only where the bake's own Python is installed
describe.skipIf(!existsSync(python))('the skyline rules', () => {
  it('pass their own tests', () => { execFileSync(python, [root + 'cities/chicago/bake/test_skyline.py'], { encoding: 'utf8', stdio: 'pipe' }); });
});
