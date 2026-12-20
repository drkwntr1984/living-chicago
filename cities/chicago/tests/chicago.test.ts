import { describe, expect, it } from 'vitest';
import { localTime } from '../../../server/src/core/adapter.ts';
import { BOUNDS, CENTER, inBounds } from '../../../shared/model.ts';
import { CITY } from '../../../shared/city.ts';

// What is true of Chicago in particular. The tests every city must pass are in tests/.
describe('the place', () => {
  it('keeps Chicago time across DST', () => {
    expect(localTime('2026-12-12 12:15')).toBe(Date.parse('2026-12-12T12:15:00-06:00'));
    expect(localTime('2026-07-04T21:30:00')).toBe(Date.parse('2026-07-04T21:30:00-05:00'));
  });
  it('is the city frame, centred on the Loop', () => {
    expect(CITY.id).toBe('chicago');
    expect(CITY.tz).toBe('America/Chicago');
    expect(CENTER).toEqual({ lat: 41.8781, lon: -87.6298 });
    expect(BOUNDS).toEqual({ south: 41.62, west: -87.98, north: 42.08, east: -87.525 });
  });
  it('holds both airports, Evanston and Oak Park', () => {
    for (const [lat, lon] of [[41.9742, -87.9073], [41.7868, -87.7522], [42.0451, -87.6877], [41.885, -87.7845]]) expect(inBounds(lat, lon)).toBe(true);
  });
  it('tracks runways at O\'Hare', () => {
    expect(CITY.airport?.icao).toBe('KORD');
    expect(CITY.airport?.runways?.length).toBeGreaterThanOrEqual(6);
  });
});
