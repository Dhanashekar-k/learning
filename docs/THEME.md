# Look and motion

All styling is in `app/src/styles.css`. The tokens at the top control both themes; the "Look and motion layer"
at the end holds the shapes, the dark-theme surfaces and every animation.

## Dark theme ("Hearth")
- Warm espresso surfaces (`--bg #14110e`, `--surface #1c1814`, `--surface-2 #241f1a`), cream text (`--text #efe6d8`),
  peach accent (`--primary #eaa67a`). Muted text is 5.5:1 or better against every surface.
- Track accents are softened in dark mode through `--tc-<track id>`. Views get a track's colour from `tc(track)` in
  `app/src/ui/lib.tsx`, which falls back to the pack colour, so a new track works without CSS changes.
- A faint warm glow and grain sit behind the page (drawn once, no blending).

## Type
- Headings and big numbers use Fraunces (SOFT axis, Latin subset, 62 KB), self-hosted in `app/src/fonts/`
  under the SIL Open Font License (`Fraunces-OFL.txt`). Body text stays the system font.

## Motion
- Durations `--t1` 120 ms, `--t2` 220 ms, `--t3` 400 ms; curves `--ease` (settle) and `--ease-pop` (small overshoot).
- Only transform and opacity move; colours fade. Fill mode is `backwards`, so no element keeps a transform after
  its entrance (a kept transform would break `position: fixed` children such as the board's drag ghost).
- Pages rise in on each route change (the page wrapper in `shell.tsx` is keyed by the route path; the task drawer
  uses the query string, so opening a task does not replay it). Track cards, grids, unit lists and board columns stagger.
- Progress bars fill from the left on arrival; checkboxes pop and their label gets a drawn strike; choosing
  Completed glows once; drawers slide, modals and toasts rise; the sync dot breathes only while syncing.
- `prefers-reduced-motion: reduce` (iOS: Settings › Accessibility › Motion › Reduce Motion) turns all of it off.
