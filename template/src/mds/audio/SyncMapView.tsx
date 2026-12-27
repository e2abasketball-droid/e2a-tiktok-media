// MDS v1 — SyncMapView: review strip for a syncmap.json (tools/mds/mds_audio_sync.py).
// Voice waveform (white) over the music waveform (deep gold), speech regions, beat grid (downbeats taller),
// typed cue markers with labels, flagged pauses, and a playhead. For REVIEW renders and edit planning, not for
// published reels.
import React from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import {C, FONT, TRACK} from '../core/tokens';
import {SyncMap, CueType} from './useSyncCue';

const CUE_LABEL: Record<CueType, string> = {
  title_in: 'title', stat_reveal: 'stat', screen: 'screen', basket: 'basket', visual_hit: 'hit', scene_change: 'scene',
  photo_reveal: 'photo', product_in: 'product', logo_in: 'logo in', logo_out: 'logo out',
};

export type SyncMapViewProps = {
  syncmap: SyncMap;
  x?: number; y?: number; w?: number; h?: number;
  /** seconds shown; default = whole map. With a window shorter than the map, the view scrolls with the playhead. */
  window?: number;
  /** offset (s) between composition time and syncmap time */
  offset?: number;
  showLabels?: boolean;
  title?: string;
};

export const SyncMapView: React.FC<SyncMapViewProps> = ({syncmap: sm, x = 64, y = 1500, w = 952, h = 150, window, offset = 0, showLabels = true, title = 'Sync map'}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps + offset;
  const dur = sm.meta.duration;
  const win = window ?? dur;
  const t0 = win >= dur ? 0 : Math.max(0, Math.min(dur - win, t - win * 0.35));
  const px = (s: number) => ((s - t0) / win) * w;
  const vis = (s: number) => s >= t0 - 0.01 && s <= t0 + win + 0.01;
  const waveH = h * 0.62, mid = h * 0.42;
  const wfV = sm.waveform_voice ?? [], wfM = sm.waveform_music ?? [];
  const wfFps = wfV.length / dur || fps;
  const bars = (wf: number[], color: string, scale: number, keyp: string) => {
    const out: React.ReactNode[] = [];
    const step = Math.max(1, Math.round(wf.length / (w / 4)));
    for (let i = 0; i < wf.length; i += step) {
      const s = i / wfFps;
      if (!vis(s)) continue;
      const v = Math.max(...wf.slice(i, i + step));
      const bh = Math.max(1.5, v * waveH * scale);
      out.push(<rect key={keyp + i} x={px(s)} y={mid - bh / 2} width={Math.max(1.5, (w / (win * wfFps)) * step - 1)} height={bh} fill={color} rx={1} />);
    }
    return out;
  };
  const beats = sm.music?.beats ?? [], downs = new Set((sm.music?.downbeats ?? []).map((b) => b.toFixed(3)));
  const cues = sm.cues.filter((c) => typeof c.t === 'number' && vis(c.t));
  return (
    <div style={{position: 'absolute', left: x, top: y, width: w, height: h + 54}}>
      <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', marginBottom: 8}}>
        <span style={{fontFamily: FONT.sub, fontWeight: 700, fontSize: 24, letterSpacing: TRACK.label, textTransform: 'uppercase', color: C.mist}}>{title}</span>
        <span style={{fontFamily: FONT.sub, fontWeight: 500, fontSize: 22, color: C.haze}}>
          {sm.meta.tempo_bpm ?? sm.music?.tempo_bpm ? `${(sm.music?.tempo_bpm ?? 0).toFixed(0)} bpm est. · ` : ''}{t.toFixed(2)} s
        </span>
      </div>
      <svg width={w} height={h} style={{overflow: 'visible', display: 'block'}}>
        <rect x={0} y={0} width={w} height={h} fill="rgba(6,17,42,0.55)" rx={6} />
        {(sm.speech ?? []).map(([a, b], i) => (vis(a) || vis(b)) && (
          <rect key={'s' + i} x={Math.max(0, px(a))} y={mid - waveH / 2 - 4} width={Math.max(0, Math.min(w, px(b)) - Math.max(0, px(a)))} height={waveH + 8} fill="rgba(255,255,255,0.05)" />
        ))}
        {beats.filter(vis).map((b, i) => {
          const d = downs.has(b.toFixed(3));
          return <line key={'b' + i} x1={px(b)} x2={px(b)} y1={d ? 4 : h * 0.12} y2={d ? h - 4 : h * 0.72} stroke={d ? 'rgba(201,162,77,0.45)' : 'rgba(255,255,255,0.12)'} strokeWidth={d ? 1.5 : 1} />;
        })}
        {bars(wfM, 'rgba(169,132,47,0.55)', 0.8, 'm')}
        {bars(wfV, 'rgba(255,255,255,0.85)', 1, 'v')}
        {(sm.pauses ?? []).filter((p) => p.flag && vis(p.start)).map((p, i) => (
          <rect key={'p' + i} x={px(p.start)} y={h - 10} width={Math.max(2, px(p.end) - px(p.start))} height={6} fill={C.goldLight} opacity={0.8} />
        ))}
        {cues.map((c, i) => {
          const cx = px(c.t);
          const passed = t >= c.t;
          const row = i % 2;
          return (
            <g key={'c' + i}>
              <line x1={cx} x2={cx} y1={0} y2={h} stroke={passed ? C.gold : 'rgba(201,162,77,0.5)'} strokeWidth={2} />
              <path d={`M ${cx - 7} ${h + 2} L ${cx + 7} ${h + 2} L ${cx} ${h + 12} Z`} transform={`rotate(180 ${cx} ${h + 7})`} fill={passed ? C.gold : 'rgba(201,162,77,0.5)'} />
              {showLabels && (
                <text x={cx} y={h + 30 + row * 22} textAnchor="middle" fontFamily="Barlow Semi Condensed" fontWeight={600} fontSize={20} fill={passed ? C.white : C.haze}>{CUE_LABEL[c.type]}</text>
              )}
            </g>
          );
        })}
        <line x1={px(t)} x2={px(t)} y1={-6} y2={h + 6} stroke={C.white} strokeWidth={2.5} />
      </svg>
    </div>
  );
};
