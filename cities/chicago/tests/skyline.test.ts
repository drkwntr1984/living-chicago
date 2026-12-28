import { describe, expect, it } from 'vitest';
import { existsSync, readFileSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { gunzipSync } from 'node:zlib';
import { tilesCity, tilesDir } from '../../../server/src/core/load.ts';
import { CITY } from '../../../shared/city.ts';
import { decodeTile } from '../../../web/src/engine/codec.ts';

const city = tilesDir();
const tile = (kind: string, tx: number, ty: number) => {
  const z = gunzipSync(readFileSync(`${city}/${kind}/${tx}_${ty}.bin.gz`));
  return decodeTile(z.buffer.slice(z.byteOffset, z.byteOffset + z.byteLength) as ArrayBuffer);
};
/** Every record in building tile (tx, ty) that carries this name, in metres from the tile's centre (x east, n north); [] when none does. */
function records(tx: number, ty: number, name: string) {
  const { head, s } = tile('b', tx, ty), k = (head.names as string[]).indexOf(name), out: { x0: number; n0: number; x1: number; n1: number; base: number; top: number }[] = [];
  // info: seven values a building, x0 n0 x1 n1 base top name, lengths in quarter metres; name 0 means it has none
  if (k > 0) for (let i = 0; i < s.info.length; i += 7) if (s.info[i + 6] === k) {
    const [x0, n0, x1, n1, base, top] = Array.from(s.info.subarray(i, i + 6) as Int16Array, (v) => v / 4);
    out.push({ x0, n0, x1, n1, base, top });
  }
  return out;
}
/** The drawn heights, in metres, of those records. */
const heights = (tx: number, ty: number, name: string) => records(tx, ty, name).map((r) => r.top - r.base);
const near = (h: number[], x: number) => h.some((v) => Math.abs(v - x) <= 1);
/** East-west spread, in metres, of the `kind` tile's vertices inside the box around those records and lo to hi metres above their lowest base. */
function widthBetween(kind: string, tx: number, ty: number, name: string, lo: number, hi: number): number {
  const rs = records(tx, ty, name); expect(rs.length).toBeGreaterThan(0);
  // a metre of margin: records are rounded to a quarter metre, vertices to a sixteenth
  const x0 = Math.min(...rs.map((r) => r.x0)) - 1, x1 = Math.max(...rs.map((r) => r.x1)) + 1, n0 = Math.min(...rs.map((r) => r.n0)) - 1, n1 = Math.max(...rs.map((r) => r.n1)) + 1;
  const base = Math.min(...rs.map((r) => r.base)), p = tile(kind, tx, ty).s.p as Int16Array; let w = Infinity, e = -Infinity;
  for (let i = 0; i < p.length; i += 4) {
    const x = p[i] / 16, up = p[i + 1] / 16 - base, n = -p[i + 2] / 16;
    if (x >= x0 && x <= x1 && n >= n0 && n <= n1 && up >= lo && up <= hi) { w = Math.min(w, x); e = Math.max(e, x); }
  }
  return e - w;
}
/** How far, in metres, the `kind` tile's vertices inside the box around those records reach above the records' lowest base, and above the height stored for them. */
function reach(kind: string, tx: number, ty: number, name: string) {
  const rs = records(tx, ty, name); expect(rs.length).toBeGreaterThan(0);
  const x0 = Math.min(...rs.map((r) => r.x0)) - 1, x1 = Math.max(...rs.map((r) => r.x1)) + 1, n0 = Math.min(...rs.map((r) => r.n0)) - 1, n1 = Math.max(...rs.map((r) => r.n1)) + 1;
  const base = Math.min(...rs.map((r) => r.base)), s = tile(kind, tx, ty).s, p = s.p as Int16Array, a = s.a as Uint8Array; let up = -Infinity, over = -Infinity;
  // p: x, height, south in sixteenths of a metre, then the height above the wall's own base in eighths; a: style, random, stored height, tint
  for (let i = 0; i < p.length; i += 4) {
    const x = p[i] / 16, n = -p[i + 2] / 16;
    if (x >= x0 && x <= x1 && n >= n0 && n <= n1) { up = Math.max(up, p[i + 1] / 16 - base); over = Math.max(over, p[i + 3] / 8 - a[i + 2]); }
  }
  return { up, over };
}

// only when tiles are installed, and only if they are Chicago's
describe.skipIf(!existsSync(city + '/meta.json') || tilesCity() !== CITY.id)('the baked skyline', () => {
  it('gives Willis Tower its 442 m tube and its setbacks', () => {
    const h = heights(-1, 0, 'Willis Tower');
    for (const x of [442, 355, 260, 200]) expect(near(h, x)).toBe(true);
    expect(Math.max(...h)).toBeLessThanOrEqual(528);
  });
  it('stands the Hancock and the Aon Center at their part heights', () => {
    expect(near(heights(0, 2, '875 N Michigan'), 343.7)).toBe(true);
    expect(near(heights(0, 0, 'Aon Center'), 346)).toBe(true);
  });
  it('raises towers whose outline is only a podium', () => {
    expect(near(heights(0, 1, 'Marina City 1'), 179.2)).toBe(true);
    expect(near(heights(1, 1, 'St. Regis Chicago'), 349)).toBe(true);
    expect(near(heights(1, 1, 'Lake Point Tower'), 197.5)).toBe(true);
    expect(near(heights(1, 1, 'Lake Point Tower'), 12)).toBe(true);
  });
  it('still stands Two Prudential Plaza at 303 m', () => expect(Math.max(...heights(0, 0, 'Two Prudential Plaza'))).toBeCloseTo(303, 0));
  // the shader draws windows only below the stored height, which one byte limits to 255 m, and lights a wall red from just under it upward
  it.each(['b', 'm'].flatMap((kind) => ([['Two Prudential Plaza', 0, 0, 303], ['400 Lake Shore - North Tower', 1, 1, 267], ['One Bennett Park', 1, 1, 257]] as const).map((t) => [kind, ...t] as const)))(
    'keeps every wall in the %s tile of %s under its stored height', (kind, name, tx, ty, h) => {
      const { up, over } = reach(kind, tx, ty, name);
      expect(Math.abs(up - h)).toBeLessThanOrEqual(1); // the whole tower is there
      expect(over).toBeLessThanOrEqual(0.6); // the stored height is rounded to a metre
    });
  it('draws a tower that is mapped twice only once, under the right name', () => {
    expect(heights(0, 1, 'Legal Sea Foods')).toEqual([]);
    expect(heights(0, 1, 'NBC Tower')).toHaveLength(1);
    expect(near(heights(0, 1, 'NBC Tower'), 151.5)).toBe(true);
  });
  it.each(['b', 'm'])('narrows the Hancock toward its roof in the %s tile', (kind) => {
    expect(widthBetween(kind, 0, 2, '875 N Michigan', -5, 5)).toBeGreaterThan(78);
    const top = widthBetween(kind, 0, 2, '875 N Michigan', 325, 345);
    expect(top).toBeGreaterThan(45);
    expect(top).toBeLessThan(55);
  });
});

const root = fileURLToPath(new URL('../../../', import.meta.url)), python = root + '.geo/venv-world/bin/python';
// only where the bake's own Python is installed
describe.skipIf(!existsSync(python))('the skyline rules', () => {
  it('pass their own tests', () => { execFileSync(python, [root + 'cities/chicago/bake/test_skyline.py'], { encoding: 'utf8', stdio: 'pipe' }); });
});
