// E2A Weekly MG Library v1 — COMPETITION theme components (2). Data lives in theme.ts (COMPETITIONS). No league logos.
import React from 'react';
import {useClock, C, COMPETITIONS, CompetitionId, comp} from './theme';
import {Base, Pos, Label, Display, PatternFill} from './base';

/**
 * CompetitionBadge — competition card: accent block with pattern, label (text only, no logo) and region line.
 * @param competition CompetitionId · @param sub optional line (e.g. 'ROUND 16') · @example <CompetitionBadge competition="EUROLEAGUE" sub="ROUND 16"/>
 */
export type CompetitionBadgeProps = Base & {competition: CompetitionId; sub?: string; width?: number};
export const CompetitionBadge: React.FC<CompetitionBadgeProps> = ({competition, sub, width = 600, at = 0, x, y = 760, scale, style}) => {
  const {look, P} = useClock(at);
  const cm = comp(competition);
  const p = P(0, 0.35);
  return (
    <Pos x={x} y={y} scale={scale} style={style}>
      <div style={{width, position: 'relative', overflow: 'hidden', background: look.id === 'global' ? 'transparent' : C.navy,
        border: look.id === 'global' ? `1px solid ${look.rule}` : undefined, borderLeft: `${look.id === 'global' ? 4 : 16}px solid ${cm.accent}`,
        clipPath: look.id === 'fastbreak' ? `polygon(0 0, 100% 0, calc(100% - 40px) 100%, 0 100%)` : `inset(0 ${(1 - p) * 100}% 0 0)`,
        borderRadius: look.radius, padding: '22px 30px'}}>
        <PatternFill pattern={cm.pattern} color={cm.accent} w={width} h={220} opacity={0.22} id={`cb-${competition}`} />
        <div style={{position: 'relative'}}>
          <Display size={84} color={C.white}>{cm.label}</Display>
          <Label size={24} color={cm.accent} style={{marginTop: 6}}>{sub ?? cm.region}</Label>
        </div>
      </div>
    </Pos>
  );
};

/**
 * CompetitionThemeBoard — overview of all competition themes (accent, pattern, label) for reference / QA.
 * @example <CompetitionThemeBoard/>
 */
export const CompetitionThemeBoard: React.FC<Base> = ({at = 0, x, y = 380, scale, style}) => {
  const {look, P} = useClock(at);
  const ids = Object.keys(COMPETITIONS) as CompetitionId[];
  return (
    <Pos x={x} y={y} scale={scale} style={style}>
      <div style={{width: 940, display: 'flex', flexWrap: 'wrap', gap: 20}}>
        {ids.map((id, i) => {
          const cm = COMPETITIONS[id];
          const p = P(0.05 + i * 0.06, 0.3);
          return (
            <div key={id} style={{width: 460, height: 210, position: 'relative', overflow: 'hidden', opacity: p, transform: `translateY(${(1 - p) * 20}px)`,
              background: look.id === 'global' ? 'rgba(7,18,38,0.6)' : C.navy, border: `1px solid ${look.id === 'global' ? look.rule : 'rgba(255,255,255,0.1)'}`,
              borderTop: `6px solid ${cm.accent}`, borderRadius: look.radius}}>
              <PatternFill pattern={cm.pattern} color={cm.accent} w={460} h={210} opacity={0.2} id={`tb-${id}`} />
              <div style={{position: 'absolute', left: 24, top: 22}}>
                <Display size={58} color={C.white}>{cm.label}</Display>
                <Label size={20} color={cm.accent} style={{marginTop: 4}}>{cm.region}</Label>
                <Label size={18} style={{marginTop: 18}}>{cm.accent} · {cm.pattern}</Label>
              </div>
            </div>
          );
        })}
      </div>
    </Pos>
  );
};
