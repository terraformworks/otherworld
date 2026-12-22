// Every app reads flow.json. This makes sure no choice leads nowhere and every step can be reached.
import fs from "node:fs";
const f = JSON.parse(fs.readFileSync(new URL("flow.json", import.meta.url))), seen = new Set(), bad = [], ends = [];
(function walk(id, path) {
  const s = f.steps[id]; if (!s) return bad.push(`${path.join(" > ")}: no step called "${id}"`);
  if (path.length > 12) return bad.push(`${path.join(" > ")}: goes round in circles`);
  seen.add(id); if (!s.title) bad.push(`${id}: no title`);
  const ids = (s.choices || []).map((c) => c.id); if (new Set(ids).size !== ids.length) bad.push(`${id}: two choices share an id`);
  if (!ids.length) { if (!s.body) bad.push(`${id}: an ending with nothing to say`); ends.push(path.join(" > ")); }
  for (const c of s.choices || []) walk(c.next, [...path, c.id]);
})(f.start, []);
for (const id of Object.keys(f.steps)) if (!seen.has(id)) bad.push(`${id}: nothing leads here`);
console.log(bad.length ? bad.join("\n") : `Every way through:\n${ends.join("\n")}`); process.exit(bad.length ? 1 : 0);
