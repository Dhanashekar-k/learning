import { useEffect, useMemo, useRef, useState } from 'preact/hooks';
import type { ComponentChildren } from 'preact';
import { marked, type TokenizerAndRendererExtension } from 'marked';
import DOMPurify from 'dompurify';
import katex from 'katex';
import hljs from 'highlight.js/lib/common';
import { store } from '../core/store';
import { app } from '../core/app';
import { sync, type SyncStatus } from '../core/sync';
import type { Status } from '../core/types';
import { STATUS_LABEL } from '../core/types';

// ------------------------------------------------------------------ re-render on any data change
export function useData() {
  const [, set] = useState(0);
  useEffect(() => {
    const f = () => set((x) => x + 1);
    const a = store.subscribe(f), b = app.subscribe(f);
    return () => { a(); b(); };
  }, []);
  return app.cur;
}
export function useSync(): SyncStatus {
  const [s, set] = useState(sync.status);
  useEffect(() => sync.subscribe(set), []);
  return s;
}

// ------------------------------------------------------------------ router: "#/a/b?x=1"
export interface Route { parts: string[]; q: URLSearchParams; path: string }
export function parseHash(h = location.hash): Route {
  const raw = h.replace(/^#\/?/, '');
  const [path, qs] = raw.split('?');
  return { parts: path.split('/').filter(Boolean).map(decodeURIComponent), q: new URLSearchParams(qs || ''), path: '/' + path };
}
export function useRoute(): Route {
  const [r, set] = useState(parseHash());
  useEffect(() => { const f = () => set(parseHash()); addEventListener('hashchange', f); return () => removeEventListener('hashchange', f); }, []);
  return r;
}
export function go(path: string) { location.hash = '#' + path; }
export function withQuery(key: string, val: string | null) {
  const r = parseHash();
  if (val === null) r.q.delete(key); else r.q.set(key, val);
  const qs = r.q.toString();
  location.hash = '#' + r.path + (qs ? '?' + qs : '');
}
export const openTask = (id: string) => withQuery('task', id);

// ------------------------------------------------------------------ markdown with math and code
const mathBlock: TokenizerAndRendererExtension = {
  name: 'mathBlock', level: 'block',
  start(src: string) { const i = src.search(/\$\$|\\\[/); return i < 0 ? undefined : i; },
  tokenizer(src: string) {
    const m = /^\$\$([\s\S]+?)\$\$/.exec(src) || /^\\\[([\s\S]+?)\\\]/.exec(src);
    if (m) return { type: 'mathBlock', raw: m[0], text: m[1].trim() };
  },
  renderer(t: any) { return katexHtml(t.text, true); },
};
const mathInline: TokenizerAndRendererExtension = {
  name: 'mathInline', level: 'inline',
  start(src: string) { const i = src.indexOf('\\('); return i < 0 ? undefined : i; },
  tokenizer(src: string) {
    const m = /^\\\(([\s\S]+?)\\\)/.exec(src);
    if (m) return { type: 'mathInline', raw: m[0], text: m[1].trim() };
  },
  renderer(t: any) { return katexHtml(t.text, false); },
};
function katexHtml(tex: string, display: boolean) {
  try { return katex.renderToString(tex, { displayMode: display, throwOnError: false, output: 'htmlAndMathml' }); }
  catch { return `<code>${tex.replace(/</g, '&lt;')}</code>`; }
}
function slugify(s: string) { return s.toLowerCase().replace(/<[^>]+>/g, '').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 64); }
marked.use({
  extensions: [mathBlock, mathInline], gfm: true, breaks: false,
  renderer: {
    heading({ tokens, depth }: any) {
      const text = (this as any).parser.parseInline(tokens);
      return `<h${depth} id="h-${slugify(text)}">${text}</h${depth}>\n`;
    },
  },
});
DOMPurify.addHook('afterSanitizeAttributes', (node: Element) => {
  if (node.tagName === 'A' && node.getAttribute('href')?.match(/^https?:/)) { node.setAttribute('target', '_blank'); node.setAttribute('rel', 'noopener noreferrer'); }
});
export function mdToHtml(md: string) {
  return DOMPurify.sanitize(marked.parse(md || '', { async: false }) as string, { ADD_ATTR: ['target'] });
}

type TocEntry = { id: string; text: string; level: number };

/** Split Markdown at top-level "## " headings that are outside code fences: the preamble, then one chunk per section. */
export function splitSections(md: string): string[] {
  const out: string[] = []; let cur: string[] = []; let fence: string | null = null;
  for (const line of md.split('\n')) {
    const f = /^\s*(```+|~~~+)/.exec(line);
    if (f) { if (fence === null) fence = f[1][0]; else if (f[1][0] === fence) fence = null; }
    if (fence === null && /^## /.test(line) && cur.some((l) => l.trim())) { out.push(cur.join('\n')); cur = []; }
    cur.push(line);
  }
  if (cur.some((l) => l.trim())) out.push(cur.join('\n'));
  return out;
}
function tocFromSource(md: string): TocEntry[] {
  const out: TocEntry[] = [];
  for (const t of marked.lexer(md) as any[]) if (t.type === 'heading' && t.depth <= 3) {
    const html = marked.parseInline(t.text, { async: false }) as string;
    const tmp = document.createElement('div'); tmp.innerHTML = DOMPurify.sanitize(html);
    out.push({ id: 'h-' + slugify(html), text: tmp.textContent || '', level: t.depth });
  }
  return out;
}
/** Documents longer than this are mounted a few sections at a time (a 140 KB sheet laid out whole crashed iOS WebKit). */
export const LONG_MD = 40000;

export function Markdown(props: { md: string; compact?: boolean; onToc?: (h: TocEntry[]) => void }) {
  return props.md.length > LONG_MD && !props.compact ? <LongMarkdown {...props} /> : <ShortMarkdown {...props} />;
}

/** Long documents: the first sections render at once; the rest mount as the reader nears them. Sections far off screen
 *  also skip layout and painting (content-visibility), so memory stays bounded however long the document is. */
function LongMarkdown({ md, onToc }: { md: string; onToc?: (h: TocEntry[]) => void }) {
  const chunks = useMemo(() => splitSections(md), [md]);
  const [n, setN] = useState(Math.min(3, chunks.length));
  const end = useRef<HTMLDivElement>(null);
  useEffect(() => { setN(Math.min(3, chunks.length)); }, [chunks]);
  useEffect(() => {
    if (!onToc) return;
    const toc = tocFromSource(md);
    // A contents entry for a section not mounted yet mounts everything up to it first.
    (onToc as any)(toc.map((h) => ({ ...h, mount: () => setN(chunks.length) })));
  }, [md]);
  useEffect(() => {
    const el = end.current; if (!el || n >= chunks.length) return;
    if (!('IntersectionObserver' in window)) { setN(chunks.length); return; }
    const io = new IntersectionObserver((es) => { if (es.some((e) => e.isIntersecting)) setN((x) => Math.min(chunks.length, x + 2)); }, { rootMargin: '1600px 0px' });
    io.observe(el);
    return () => io.disconnect();
  }, [n, chunks]);
  return <div class="md-long" data-sections={chunks.length} data-mounted={n}>
    {chunks.slice(0, n).map((c, i) => <section class="mdsec" key={i}><ShortMarkdown md={c} /></section>)}
    {n < chunks.length && <div ref={end} class="mdsec-more muted small">Loading the next section…</div>}
  </div>;
}

function ShortMarkdown({ md, compact, onToc }: { md: string; compact?: boolean; onToc?: (h: TocEntry[]) => void }) {
  const ref = useRef<HTMLDivElement>(null);
  const html = useMemoStr(md);
  useEffect(() => {
    const el = ref.current; if (!el) return;
    const pres = Array.from(el.querySelectorAll('pre'));
    const io = 'IntersectionObserver' in window ? new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) { highlight(e.target as HTMLElement); io!.unobserve(e.target); } }), { rootMargin: '400px' }) : null;
    for (const pre of pres) {
      if (!pre.querySelector('.copy')) {
        const b = document.createElement('button');
        b.className = 'btn sm copy'; b.type = 'button'; b.textContent = 'Copy';
        b.onclick = () => { copyText(pre.querySelector('code')?.textContent || pre.textContent || ''); b.textContent = 'Copied'; setTimeout(() => (b.textContent = 'Copy'), 1200); };
        pre.appendChild(b);
      }
      if (io) io.observe(pre); else highlight(pre);
    }
    if (onToc) onToc(Array.from(el.querySelectorAll('h1,h2,h3')).map((h) => ({ id: h.id, text: h.textContent || '', level: +h.tagName[1] })));
    return () => io?.disconnect();
  }, [html]);
  return <div ref={ref} class={'md' + (compact ? ' compact' : '')} dangerouslySetInnerHTML={{ __html: html }} />;
}
const mdCache = new Map<string, string>();
function useMemoStr(md: string) {
  let h = mdCache.get(md);
  if (h === undefined) { h = mdToHtml(md); if (md.length < 20000) { if (mdCache.size > 500) mdCache.clear(); mdCache.set(md, h); } }
  return h;
}
function highlight(pre: HTMLElement) {
  const code = pre.querySelector('code');
  if (!code || code.dataset.hl) return;
  code.dataset.hl = '1';
  if (!/language-\w/.test(code.className)) return; // never guess a language for plain blocks
  if ((code.textContent || '').length > 60000) return;
  try { hljs.highlightElement(code); } catch { /* unknown language */ }
}
export function Code({ code, lang = 'python' }: { code: string; lang?: string }) {
  return <Markdown md={'```' + lang + '\n' + code + '\n```'} />;
}

export async function copyText(t: string) {
  try { await navigator.clipboard.writeText(t); toast('Copied'); }
  catch {
    const ta = document.createElement('textarea'); ta.value = t; document.body.appendChild(ta); ta.select();
    try { document.execCommand('copy'); toast('Copied'); } catch { toast('Copy failed: select the text and copy it'); }
    ta.remove();
  }
}

// ------------------------------------------------------------------ toast
let toastSet: ((m: string) => void) | null = null;
export function toast(m: string) { toastSet?.(m); }
export function Toaster() {
  const [m, setM] = useState('');
  useEffect(() => { let t: any; toastSet = (x) => { setM(x); clearTimeout(t); t = setTimeout(() => setM(''), 2600); }; }, []);
  return m ? <div class="toast" role="status">{m}</div> : null;
}

// ------------------------------------------------------------------ small components
export function Bar({ pct, color }: { pct: number; color?: string }) {
  return <div class="bar" style={color ? { '--c': color } as any : undefined} role="progressbar" aria-valuenow={Math.round(pct)} aria-valuemin={0} aria-valuemax={100}>
    <span style={{ width: `${Math.max(0, Math.min(100, pct))}%` }} /></div>;
}
/** Track accent as CSS: the theme may soften a track's pack colour through --tc-<id>; the pack colour is the fallback. */
export function tc(t: { id: string; color: string }) { return `var(--tc-${t.id}, ${t.color})`; }
export function StatusChip({ s }: { s: Status }) { return <span class={`chip st-${s}`}>{STATUS_LABEL[s]}</span>; }
export function TrackChip({ id }: { id: string }) {
  const t = app.cur?.track.get(id); if (!t) return null;
  return <span class="chip track" style={{ '--c': tc(t) } as any} title={t.name}>{t.short}</span>;
}
export function Origin({ o }: { o: string }) {
  if (o === 'original') return <span class="chip outline" title="From your existing projects">Original</span>;
  if (o === 'adapted') return <span class="chip outline" title="Adapted from your existing projects">Adapted</span>;
  return <span class="chip orig-new" title="Written for this platform">New</span>;
}
export function Modal({ title, onClose, children, footer }: { title: ComponentChildren; onClose: () => void; children: ComponentChildren; footer?: ComponentChildren }) {
  useEffect(() => { const f = (e: KeyboardEvent) => e.key === 'Escape' && onClose(); addEventListener('keydown', f); return () => removeEventListener('keydown', f); }, []);
  return <div class="modal-wrap" onClick={(e) => e.target === e.currentTarget && onClose()}>
    <div class="modal" role="dialog" aria-modal="true"><header><h2>{title}</h2></header><div class="body">{children}</div>{footer && <footer>{footer}</footer>}</div>
  </div>;
}
export function Empty({ children }: { children: ComponentChildren }) { return <div class="empty">{children}</div>; }

export function Icon({ n, s = 16 }: { n: string; s?: number }) {
  const p: Record<string, string> = {
    home: 'M3 10.5 12 3l9 7.5V21h-6v-6H9v6H3z', tracks: 'M4 5h16M4 12h16M4 19h16', board: 'M4 4h4v16H4zM10 4h4v10h-4zM16 4h4v13h-4z',
    roadmap: 'M3 6h8M7 12h10M5 18h14', library: 'M5 4h3v16H5zM10 4h3v16h-3zM15.5 4.5l3-.8 4 15.5-3 .8z', code: 'm8 7-5 5 5 5M16 7l5 5-5 5',
    assess: 'M9 11l2 2 4-4M5 4h14v16H5z', revision: 'M4 12a8 8 0 1 0 3-6.2M4 4v4h4', bookmark: 'M6 3h12v18l-6-4-6 4z', notes: 'M5 3h10l4 4v14H5zM14 3v5h5',
    chart: 'M4 20V10M10 20V4M16 20v-7M22 20H2', settings: 'M12 15a3 3 0 1 0 0-6 3 3 0 0 0 0 6zM19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-1.1-1.5 1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.8 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1a1.7 1.7 0 0 0 1.5-1.1 1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.8.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.8V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z',
    calendar: 'M4 6h16v14H4zM4 10h16M8 3v4M16 3v4M8 14h2M14 14h2M8 17h2', sun: 'M12 16a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4', moon: 'M20 14.5A8 8 0 1 1 9.5 4a6.5 6.5 0 0 0 10.5 10.5z', flame: 'M12 22c4 0 7-2.7 7-6.6 0-3.9-3-6.4-4-9.4-1 2-2 3-3.5 3.6C11 7 10.5 4.5 11 2 7 4.5 5 8.6 5 12.4 5 19 8 22 12 22z',
    search: 'M11 18a7 7 0 1 0 0-14 7 7 0 0 0 0 14zM21 21l-5-5', menu: 'M3 6h18M3 12h18M3 18h18', collapse: 'M15 6l-6 6 6 6', expand: 'M9 6l6 6-6 6',
    spark: 'M12 3v4M12 17v4M3 12h4M17 12h4M6 6l2.5 2.5M15.5 15.5 18 18M6 18l2.5-2.5M15.5 8.5 18 6', copy: 'M9 9h11v11H9zM5 15H4V4h11v1',
    timer: 'M12 22a8 8 0 1 0 0-16 8 8 0 0 0 0 16zM12 10v4l2.5 1.5M9 2h6', question: 'M9.1 9a3 3 0 0 1 5.8 1c0 2-3 2.5-3 4.5M12 18h.01M12 22a10 10 0 1 0 0-20 10 10 0 0 0 0 20z',
    close: 'M6 6l12 12M18 6 6 18', star: 'M12 3l2.8 5.8 6.2.9-4.5 4.4 1.1 6.2L12 17.4l-5.6 2.9 1.1-6.2L3 9.7l6.2-.9z', plus: 'M12 5v14M5 12h14', link: 'M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1',
  };
  return <svg width={s} height={s} viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d={p[n] || ''} /></svg>;
}

export function download(name: string, text: string, type = 'application/json') {
  const blob = new Blob([text], { type });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob); a.download = name; document.body.appendChild(a); a.click();
  setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
}
export function readFile(file: File): Promise<string> {
  return new Promise((res, rej) => { const r = new FileReader(); r.onload = () => res(String(r.result)); r.onerror = () => rej(r.error); r.readAsText(file); });
}
export function plural(n: number, w: string) { return `${n} ${w}${n === 1 ? '' : 's'}`; }
