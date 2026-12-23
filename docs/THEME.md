# Look and motion

All styling is in `app/src/styles.css`. The tokens at the top define the four sky phases; the "Look and motion layer"
at the end holds the sky backdrop, glass placards, shapes, the hero and calendar styles, and every animation.

## Sky theme
- Settings › Theme, default **Follow the time of day** (`core/sky.ts`): dawn 5–8 am, day 8 am–5 pm, dusk 5–8 pm,
  night 8 pm–5 am, on the device clock. The shell re-applies the theme at the next boundary and when the app comes back
  to the foreground. A phase can be pinned (Night, Dusk, Dawn, Day), or "Match the device" (night or day). Old settings
  map over: light is Day, dark is Night.
- `<html data-sky="dawn|day|dusk|night" data-theme="dark">`: every phase is a dark sky (day is a blue-daylight shade, never white); `data-theme` keeps the old dark selectors working. Text is at least 7:1 at night and dusk and 5.3:1 by day, measured on placards over the brightest part of the sky.
- Backdrop (`ui/sky.tsx`): gradient per phase, horizon glow, three star layers drawn once as box-shadows (seeded),
  a faint nebula at night, two rare shooting stars, soft drifting clouds in the blue daylight. Settings › Sky motion › Still sky stops it.
- Placards are translucent (`--glass`) so the sky shows through; only the top bar, drawers, modals and the hero blur
  what is behind them, because blur is costly on phones.
- Track accents are softened in dark phases through `--tc-<track id>`; views use `tc(track)` from `ui/lib.tsx`.
- Hover (mouse only): placards with `.glow` lift, their edge lights in the track colour, and a soft light follows the
  pointer (`useSpotlight`, one update per frame).

## Home and Calendar
- Home opens with a greeting that follows the clock (morning 5–12, afternoon 12–5, evening 5–9, night 9–5), using
  Settings › Name for the greeting (default Shekar); today's minutes, tasks done and streak; overall progress; a
  Continue button for the latest in-progress task; and a ring for this week against Settings › Weekly study goal.
- Calendar (`ui/views/calendar.tsx`, maths in `core/insights.ts`): week ring, streak, last 30 days, best time of day;
  a month grid (hours per day, track dots, tasks completed, click a day for its sessions and completions); minutes by
  hour of day; average by weekday; the last 12 weeks against the goal; and, per track, where the last four weeks' pace
  of completed required work leads. All of it is information only.
- Timer logs now store `startedAt`, so sessions have real start times. A manual Log time saved on the same day is
  placed just before the moment it was saved; otherwise its time of day is unknown and it counts only toward hours.

## Type
- Headings and big numbers use Fraunces (SOFT axis, Latin subset, 62 KB), self-hosted in `app/src/fonts/`
  under the SIL Open Font License (`Fraunces-OFL.txt`). Body text stays the system font.

## Motion
- Durations `--t1` 120 ms, `--t2` 220 ms, `--t3` 400 ms; curves `--ease` (settle) and `--ease-pop` (small overshoot).
- Only transform and opacity move. Entrance fill mode is `backwards`, so no element keeps a transform afterwards
  (a kept transform would break `position: fixed` children such as the board's drag ghost).
- Pages rise in on route change; cards, grids, lists and board columns stagger; bars and the week ring fill; the hour
  and week charts grow; checkboxes pop and get a drawn strike; Completed glows once; drawers slide, modals and toasts rise.
- `prefers-reduced-motion: reduce` (iOS: Settings › Accessibility › Motion › Reduce Motion) turns all of it off,
  the sky included.
