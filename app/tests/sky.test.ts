import { describe, it, expect } from 'vitest';
import { phaseAt, resolvePhase, greetingAt, minutesToNextPhase } from '../src/core/sky';
import { hourProfile, partsOf, streaks, weekStart, type DayStat, type Session } from '../src/core/insights';

const at = (h: number, m = 0) => new Date(2026, 11, 23, h, m);
describe('sky theme', () => {
  it('picks the phase from the local clock', () => {
    expect([4, 5, 7, 8, 12, 16, 17, 19, 20, 23, 0].map((h) => phaseAt(at(h)))).toEqual(
      ['night', 'dawn', 'dawn', 'day', 'day', 'day', 'dusk', 'dusk', 'night', 'night', 'night']);
  });
  it('keeps old settings working and honours a pinned phase', () => {
    expect(resolvePhase(undefined, at(13))).toBe('day');
    expect(resolvePhase('sky', at(22))).toBe('night');
    expect(resolvePhase('dark', at(13))).toBe('night');
    expect(resolvePhase('light', at(23))).toBe('day');
    expect(resolvePhase('system', at(13), true)).toBe('night');
    expect(resolvePhase('dusk', at(9))).toBe('dusk');
  });
  it('wakes at the next boundary', () => {
    expect(minutesToNextPhase(at(4, 30))).toBe(30);
    expect(minutesToNextPhase(at(16, 0))).toBe(60);
    expect(minutesToNextPhase(at(21, 0))).toBe(8 * 60);
  });
  it('greets by the time of day', () => {
    expect([6, 13, 18, 22, 2].map((h) => greetingAt(at(h)).hello)).toEqual(['Good morning', 'Good afternoon', 'Good evening', 'Good night', 'Good night']);
  });
});

describe('calendar figures', () => {
  it('spreads a session over the hours it covers', () => {
    const s: Session[] = [{ id: 'a', date: '2026-12-23', start: at(21, 40).getTime(), minutes: 50, trackId: 'dsa', targetId: 'x', timed: true }];
    const h = hourProfile(s);
    expect(h[21]).toBe(20); expect(h[22]).toBe(30); expect(h.reduce((a, b) => a + b, 0)).toBe(50);
    expect(partsOf(h).find((p) => p.id === 'night')!.v).toBe(50);
  });
  it('counts a streak up to yesterday while today is still open', () => {
    const d = (date: string, min = 30): [string, DayStat] => [date, { date, min, sessions: [], done: [], doneMin: 0, actions: 0, tracks: {} }];
    const m = new Map([d('2026-12-19'), d('2026-12-20'), d('2026-12-21'), d('2026-12-22'), d('2026-12-10'), d('2026-12-11')]);
    expect(streaks(m, '2026-12-23')).toEqual({ current: 4, longest: 4, activeDays: 6 });
    m.set('2026-12-23', d('2026-12-23')[1]);
    expect(streaks(m, '2026-12-23').current).toBe(5);
  });
  it('starts weeks on Monday', () => {
    expect(weekStart('2026-12-23')).toBe('2026-12-21'); expect(weekStart('2026-12-27')).toBe('2026-12-21'); expect(weekStart('2026-12-28')).toBe('2026-12-28');
  });
});
