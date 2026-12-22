import data from "../../shared/flow.json";

// The steps and the words come from shared/flow.json, the same file every Otherworld app reads.
export type Choice = { id: string; title: string; note?: string; next: string };
export type Step = { title: string; body?: string; choices?: Choice[]; foot?: string };
export const flow = data as { start: string; back: string; again: string; steps: Record<string, Step> };

/** Follows the choices made so far. Stops at the first one that no longer exists, so an old answer can't strand anyone. */
export function walk(path: string[]): { step: Step; path: string[] } {
  let id = flow.start; const good: string[] = [];
  for (const choice of path) { const next = flow.steps[id].choices?.find((c) => c.id === choice)?.next; if (!next || !flow.steps[next]) break; id = next; good.push(choice); }
  return { step: flow.steps[id], path: good };
}

// The address holds the path, so the browser's own back button works. A copy is kept on this device for next time.
const KEY = "otherworld.path";
const fromHash = () => location.hash.replace(/^#\/?/, "").split("/").filter(Boolean);
const saved = (): string[] => { try { const p = JSON.parse(localStorage.getItem(KEY) || "[]"); return Array.isArray(p) ? p.map(String) : []; } catch { return []; } };
export const current = () => walk(fromHash());
export const go = (path: string[]) => { location.hash = "/" + path.join("/"); };
export const keep = (path: string[]) => { try { localStorage.setItem(KEY, JSON.stringify(path)); } catch { /* private window */ } };
export function resume() {   // put earlier steps behind the saved one, so Back goes where you'd expect
  if (location.hash) return;
  const path = walk(saved()).path; history.replaceState(null, "", "#/");
  path.forEach((_, i) => history.pushState(null, "", "#/" + path.slice(0, i + 1).join("/")));
}
