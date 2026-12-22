import { render } from 'preact';
import 'katex/dist/katex.min.css';
import './styles.css';
import { App, setUpdate } from './ui/shell';
import { app } from './core/app';

render(<App />, document.getElementById('app')!);
app.init();

// Service worker: offline app shell, and updates the learner chooses to apply.
if ('serviceWorker' in navigator && import.meta.env.PROD) {
  import('virtual:pwa-register').then(({ registerSW }) => {
    const update = registerSW({
      immediate: true,
      onNeedRefresh() { setUpdate(update); },
      onRegisteredSW(_url, reg) { if (reg) setInterval(() => reg.update().catch(() => {}), 60 * 60 * 1000); },
    });
  });
}
// ask the browser to keep this origin's storage (offline curriculum and queued progress)
navigator.storage?.persist?.().catch(() => {});
