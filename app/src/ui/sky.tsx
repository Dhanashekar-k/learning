import { useEffect } from 'preact/hooks';

// The sky backdrop. Stars are painted once as box-shadows on three 1px elements (seeded, so they never jump between
// renders); CSS fades them by phase and twinkles them slowly. Nothing here re-renders after mount.
function starField(n: number, seed: number, w = 2400, h = 1600, warm = false) {
  let x = seed;
  const r = () => ((x = (x * 1103515245 + 12345) % 2147483648) / 2147483648);
  const out: string[] = [];
  for (let i = 0; i < n; i++) {
    const a = (0.45 + r() * 0.55).toFixed(2);
    const tint = warm && r() < 0.3 ? `rgba(255, 226, 168, ${a})` : r() < 0.2 ? `rgba(190, 205, 255, ${a})` : `rgba(255, 255, 255, ${a})`;
    out.push(`${Math.round(r() * w)}px ${Math.round(r() * h)}px ${tint}`);
  }
  return out.join(', ');
}
const S1 = starField(240, 7), S2 = starField(90, 31), S3 = starField(28, 113, 2400, 1600, true);

export function Sky() {
  return <div class="sky" aria-hidden="true">
    <div class="nebula" />
    <i class="stars s1" style={{ boxShadow: S1 }} />
    <i class="stars s2" style={{ boxShadow: S2 }} />
    <i class="stars s3" style={{ boxShadow: S3 }} />
    <i class="shoot" /><i class="shoot b" />
    <i class="cloud a" /><i class="cloud b" />
  </div>;
}

/** Pointer light for .glow placards: sets --mx/--my on the placard under the pointer, once per frame, mouse only. */
export function useSpotlight() {
  useEffect(() => {
    if (!matchMedia('(hover: hover) and (pointer: fine)').matches) return;
    let pending: PointerEvent | null = null, raf = 0;
    const apply = () => {
      raf = 0; const e = pending; if (!e) return;
      const el = (e.target as Element | null)?.closest?.('.glow') as HTMLElement | null;
      if (!el) return;
      const b = el.getBoundingClientRect();
      el.style.setProperty('--mx', `${e.clientX - b.left}px`); el.style.setProperty('--my', `${e.clientY - b.top}px`);
    };
    const f = (e: PointerEvent) => { pending = e; if (!raf) raf = requestAnimationFrame(apply); };
    addEventListener('pointermove', f, { passive: true });
    return () => { removeEventListener('pointermove', f); if (raf) cancelAnimationFrame(raf); };
  }, []);
}
