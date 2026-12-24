// vis3 probe: prints the stable vis3 tracks (superiority, mismatch, errors, pockets), screens, wedges, windows, cuts, drives
// and the open-space area per mark.  cd template && node --experimental-strip-types src/lab/vis3/probe.mts <play-id> [...]
import fs from 'node:fs';
import {vis3Timeline} from './layers.ts';
import {spaceField, openArea, pockets} from './space.ts';
import {viState} from '../vi/analytics.ts';
for (const id of process.argv.slice(2)) {
  const play = JSON.parse(fs.readFileSync(`tactical/plays/${id}.json`, 'utf8'));
  const t0 = Date.now();
  const tl = vis3Timeline(play, 15);
  console.log('==', id, play.duration, (Date.now()-t0)+'ms');
  const seg = (k: string) => { const tr = tl.tracks[k]; const out: string[] = []; let cur: string|null = null, s0 = 0; tr.forEach((v,i)=>{ if (v!==cur){ if(cur) out.push(`${cur}@${(s0/15).toFixed(2)}-${(i/15).toFixed(2)}`); cur=v; s0=i;} }); if(cur) out.push(`${cur}@${(s0/15).toFixed(2)}-end`); return out.join(' '); };
  for (const k of Object.keys(tl.tracks).sort()) console.log(' ', k, seg(k));
  console.log(' screens', tl.screens.map(s=>`${s.kind} ${s.screener}>${s.user} def ${s.userDef} set ${s.tSet} go ${s.tGo}`));
  console.log(' wedges', tl.wedges.map(w=>`${w.screen.screener}>${w.screen.user} ang ${w.angle} inWay ${w.inWay} gap ${w.blockGap}`));
  console.log(' windows', tl.windows.map(w=>`${w.user} ${w.t0}-${w.t1} peak ${w.peak}`));
  console.log(' cuts', tl.cuts, 'drives', tl.drives);
  for (const mk of Object.keys(play.marks)) { const s = viState(play, play.marks[mk]); const f = spaceField(s); console.log('  mark', mk, play.marks[mk], 'open', openArea(f), pockets(f).slice(0,2).map(p=>`${p.key} ${p.area} ${p.owner}`).join(' | ')); }
}
