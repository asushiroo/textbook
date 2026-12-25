const fs = require('node:fs');
const sections = new Map();

for (const path of fs.readFileSync(0, 'utf8').split('\0')) {
  const match = /^(book1-ros2-dev|book2-autonomous-ops|book3-rl-physical-ai)\/chapters\/chapter(\d{2})\/(.+)$/s.exec(path);
  if (!match) continue;

  const [, dir, chapter, file] = match;
  const section = /^section(\d{2})\//.exec(file)?.[1]
    ?? new RegExp('^images/ch' + chapter + '_s(\\d{2})_').exec(file)?.[1];
  if (!section || !fs.existsSync(`${dir}/chapters/chapter${chapter}/section${section}/section.tex`)) continue;

  const name = `${dir.split('-')[0]}-ch${chapter}-s${section}`;
  sections.set(name, { dir, chapter, section, name });
}

console.log(JSON.stringify([...sections.values()]));
