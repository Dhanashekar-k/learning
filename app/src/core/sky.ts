// The sky theme: the time of day picks one of four looks (dawn, day, dusk, night), and the greeting follows the clock.
export type Phase = 'dawn' | 'day' | 'dusk' | 'night';
export type ThemeSetting = 'sky' | 'system' | Phase | 'light' | 'dark';
export const PHASES: Phase[] = ['dawn', 'day', 'dusk', 'night'];
export const PHASE_LABEL: Record<Phase, string> = { dawn: 'Dawn', day: 'Day', dusk: 'Dusk', night: 'Night' };

/** Local hour boundaries: dawn 5–8, day 8–17, dusk 17–20, night 20–5. */
export function phaseAt(d = new Date()): Phase {
  const h = d.getHours() + d.getMinutes() / 60;
  if (h >= 5 && h < 8) return 'dawn';
  if (h >= 8 && h < 17) return 'day';
  if (h >= 17 && h < 20) return 'dusk';
  return 'night';
}

/** The look to show for a theme setting. Old settings keep working: light is the day sky, dark the night sky. */
export function resolvePhase(setting: ThemeSetting | undefined, now = new Date(), prefersDark = false): Phase {
  const s = setting || 'sky';
  if (s === 'sky') return phaseAt(now);
  if (s === 'system') return prefersDark ? 'night' : 'day';
  if (s === 'light') return 'day';
  if (s === 'dark') return 'night';
  return s;
}

/** Minutes until the next phase boundary, so the theme can change on time without polling every second. */
export function minutesToNextPhase(d = new Date()): number {
  const m = d.getHours() * 60 + d.getMinutes();
  const edges = [5 * 60, 8 * 60, 17 * 60, 20 * 60, 29 * 60];
  for (const e of edges) if (e > m) return e - m;
  return 5 * 60 + 24 * 60 - m;
}

/** Morning 5–12, afternoon 12–17, evening 17–21, night 21–5. */
export function greetingAt(d = new Date()): { hello: string; line: string; part: 'morning' | 'afternoon' | 'evening' | 'night' } {
  const h = d.getHours();
  if (h >= 5 && h < 12) return { part: 'morning', hello: 'Good morning', line: 'A clear head and a fresh page. Start with the hardest thing.' };
  if (h >= 12 && h < 17) return { part: 'afternoon', hello: 'Good afternoon', line: 'Keep the streak warm: one focused block is enough.' };
  if (h >= 17 && h < 21) return { part: 'evening', hello: 'Good evening', line: 'The first stars are out. A good hour for revision.' };
  return { part: 'night', hello: 'Good night', line: 'The quiet hours. Finish what you started, then rest.' };
}
