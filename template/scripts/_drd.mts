import fs from 'node:fs';
const {compilePlay33} = await import(process.cwd() + '/src/t3d/realism-v3-3/compile33.ts');
const play = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const c = compilePlay33(play);
for (const [id, v] of Object.entries(c) as any) for (const s of v.script) if (s.k === 'dribbleRun' || s.k === 'dribble') console.log(id, JSON.stringify(s));
