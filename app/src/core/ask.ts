// Prompts for Claude. The curriculum never depends on these: every lesson, answer and exercise is in
// the pack already. Asking is for doubts, explanations, hints and reviews of your own work. Each prompt
// stands on its own (rules, the relevant course material, your request), so it works in any new chat.
import { store } from './store';
import { k } from './progress';

export const DEFAULT_MODEL = 'Claude Opus 4.8, High effort';
export function askSettings() {
  const s = store.get<any>(k.settings) || {};
  return { target: (s.askTarget || 'web') as 'web' | 'desktop' | 'copy', model: s.askModel || DEFAULT_MODEL };
}

export * from './prompts';
