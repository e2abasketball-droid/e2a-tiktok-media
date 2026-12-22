// E2A Weekly MG Library v1 — simplified national flags drawn as SVG shapes (no external images, no coats of arms).
// viewBox 0 0 30 20 (3:2). Simplified on purpose: readable at 60–200 px, not vexillologically exact (state this if asked).
import React from 'react';

const H3 = (a: string, b: string, c: string) => (<><rect width={30} height={6.67} fill={a} /><rect y={6.67} width={30} height={6.67} fill={b} /><rect y={13.33} width={30} height={6.67} fill={c} /></>);
const V3 = (a: string, b: string, c: string) => (<><rect width={10} height={20} fill={a} /><rect x={10} width={10} height={20} fill={b} /><rect x={20} width={10} height={20} fill={c} /></>);
const star = (cx: number, cy: number, r: number, fill: string, rot = -90) => {
  const pts = Array.from({length: 10}).map((_, i) => {
    const a = ((rot + i * 36) * Math.PI) / 180, rr = i % 2 ? r * 0.42 : r;
    return `${(cx + rr * Math.cos(a)).toFixed(2)},${(cy + rr * Math.sin(a)).toFixed(2)}`;
  });
  return <polygon points={pts.join(' ')} fill={fill} />;
};

export const FLAGS: Record<string, {name: string; draw: () => React.ReactNode}> = {
  ESP: {name: 'Spain', draw: () => (<><rect width={30} height={20} fill="#AA151B" /><rect y={5} width={30} height={10} fill="#F1BF00" /></>)},
  FRA: {name: 'France', draw: () => V3('#0055A4', '#FFFFFF', '#EF4135')},
  GER: {name: 'Germany', draw: () => H3('#000000', '#DD0000', '#FFCE00')},
  ITA: {name: 'Italy', draw: () => V3('#009246', '#FFFFFF', '#CE2B37')},
  GRE: {name: 'Greece', draw: () => (<>{Array.from({length: 9}).map((_, i) => <rect key={i} y={i * 20 / 9} width={30} height={20 / 9} fill={i % 2 ? '#FFFFFF' : '#0D5EAF'} />)}
    <rect width={11.1} height={11.1} fill="#0D5EAF" /><rect x={4.44} width={2.22} height={11.1} fill="#fff" /><rect y={4.44} width={11.1} height={2.22} fill="#fff" /></>)},
  SRB: {name: 'Serbia', draw: () => H3('#C6363C', '#0C4076', '#FFFFFF')},
  LTU: {name: 'Lithuania', draw: () => H3('#FDB913', '#006A44', '#C1272D')},
  SLO: {name: 'Slovenia', draw: () => (<>{H3('#FFFFFF', '#0000FF', '#FF0000')}<path d="M 6 3.5 L 11 3.5 L 11 9 Q 8.5 12 6 9 Z" fill="#0000FF" stroke="#FF0000" strokeWidth={0.5} /></>)},
  TUR: {name: 'Türkiye', draw: () => (<><rect width={30} height={20} fill="#E30A17" /><circle cx={11} cy={10} r={5} fill="#fff" /><circle cx={12.3} cy={10} r={4} fill="#E30A17" />{star(17.2, 10, 2.2, '#fff', 180)}</>)},
  USA: {name: 'United States', draw: () => (<>{Array.from({length: 13}).map((_, i) => <rect key={i} y={i * 20 / 13} width={30} height={20 / 13} fill={i % 2 ? '#FFFFFF' : '#B22234'} />)}
    <rect width={12} height={10.77} fill="#3C3B6E" />{Array.from({length: 20}).map((_, i) => <circle key={i} cx={1.4 + (i % 5) * 2.3} cy={1.4 + Math.floor(i / 5) * 2.6} r={0.55} fill="#fff" />)}</>)},
  CAN: {name: 'Canada', draw: () => (<><rect width={30} height={20} fill="#fff" /><rect width={7.5} height={20} fill="#D80621" /><rect x={22.5} width={7.5} height={20} fill="#D80621" />
    <path d="M 15 4 L 16 6.5 L 17.8 6 L 17.2 9 L 19.5 8.2 L 18.8 10 L 20 10.6 L 16.5 13 L 16.8 14.4 L 15.3 14.1 L 15.3 16 L 14.7 16 L 14.7 14.1 L 13.2 14.4 L 13.5 13 L 10 10.6 L 11.2 10 L 10.5 8.2 L 12.8 9 L 12.2 6 L 14 6.5 Z" fill="#D80621" /></>)},
  AUS: {name: 'Australia', draw: () => (<><rect width={30} height={20} fill="#012169" />
    <path d="M 0 0 L 15 10 M 15 0 L 0 10" stroke="#fff" strokeWidth={2} /><path d="M 0 0 L 15 10 M 15 0 L 0 10" stroke="#C8102E" strokeWidth={0.7} />
    <rect x={6.2} width={2.6} height={10} fill="#fff" /><rect y={3.7} width={15} height={2.6} fill="#fff" /><rect x={6.8} width={1.4} height={10} fill="#C8102E" /><rect y={4.3} width={15} height={1.4} fill="#C8102E" />
    {star(7.5, 15, 2.2, '#fff')}{star(22.5, 16.5, 1.1, '#fff')}{star(19, 9, 1.1, '#fff')}{star(22.5, 3.5, 1.1, '#fff')}{star(26, 8, 1.1, '#fff')}{star(24.2, 11, 0.6, '#fff')}</>)},
  ARG: {name: 'Argentina', draw: () => (<>{H3('#74ACDF', '#FFFFFF', '#74ACDF')}<circle cx={15} cy={10} r={2.2} fill="#F6B40E" /></>)},
  BRA: {name: 'Brazil', draw: () => (<><rect width={30} height={20} fill="#009C3B" /><polygon points="15,2 28,10 15,18 2,10" fill="#FFDF00" /><circle cx={15} cy={10} r={4.6} fill="#002776" />
    <path d="M 10.6 9 Q 15 7.6 19.4 11" stroke="#fff" strokeWidth={0.8} fill="none" /></>)},
  JPN: {name: 'Japan', draw: () => (<><rect width={30} height={20} fill="#fff" /><circle cx={15} cy={10} r={6} fill="#BC002D" /></>)},
  CHN: {name: 'China', draw: () => (<><rect width={30} height={20} fill="#EE1C25" />{star(5, 5, 3, '#FFFF00')}{star(10, 2, 1, '#FFFF00')}{star(12, 4, 1, '#FFFF00')}{star(12, 7, 1, '#FFFF00')}{star(10, 9, 1, '#FFFF00')}</>)},
  NGA: {name: 'Nigeria', draw: () => V3('#008751', '#FFFFFF', '#008751')},
  SEN: {name: 'Senegal', draw: () => (<>{V3('#00853F', '#FDEF42', '#E31B23')}{star(15, 10, 3, '#00853F')}</>)},
  CMR: {name: 'Cameroon', draw: () => (<>{V3('#007A5E', '#CE1126', '#FCD116')}{star(15, 10, 3, '#FCD116')}</>)},
  CRO: {name: 'Croatia', draw: () => (<>{H3('#FF0000', '#FFFFFF', '#171796')}
    {Array.from({length: 12}).map((_, i) => <rect key={i} x={12 + (i % 3) * 2} y={5 + Math.floor(i / 3) * 2} width={2} height={2} fill={(i + Math.floor(i / 3)) % 2 ? '#fff' : '#FF0000'} />)}</>)},
  LAT: {name: 'Latvia', draw: () => (<><rect width={30} height={20} fill="#9E3039" /><rect y={8} width={30} height={4} fill="#fff" /></>)},
  POL: {name: 'Poland', draw: () => (<><rect width={30} height={10} fill="#fff" /><rect y={10} width={30} height={10} fill="#DC143C" /></>)},
  NZL: {name: 'New Zealand', draw: () => (<><rect width={30} height={20} fill="#012169" />
    <path d="M 0 0 L 15 10 M 15 0 L 0 10" stroke="#fff" strokeWidth={2} /><rect x={6.2} width={2.6} height={10} fill="#fff" /><rect y={3.7} width={15} height={2.6} fill="#fff" />
    <rect x={6.8} width={1.4} height={10} fill="#C8102E" /><rect y={4.3} width={15} height={1.4} fill="#C8102E" />
    {star(22, 15.5, 1.3, '#C8102E')}{star(19.5, 9, 1.1, '#C8102E')}{star(25, 8, 1.1, '#C8102E')}{star(22, 4, 1.1, '#C8102E')}</>)},
  MNE: {name: 'Montenegro', draw: () => (<><rect width={30} height={20} fill="#D3AE3B" /><rect x={1} y={1} width={28} height={18} fill="#C40308" /><circle cx={15} cy={10} r={3.5} fill="#D3AE3B" /></>)},
};
export type FlagCode = keyof typeof FLAGS;
export const FLAG_CODES = Object.keys(FLAGS);

/** raw flag SVG (no animation) — width px, 3:2 */
export const FlagSvg: React.FC<{code: string; width?: number; rounded?: number}> = ({code, width = 120, rounded = 0}) => {
  const f = FLAGS[code];
  return (
    <svg width={width} height={(width * 2) / 3} viewBox="0 0 30 20" style={{borderRadius: rounded, display: 'block', overflow: 'hidden', boxShadow: '0 0 0 1px rgba(255,255,255,0.25)'}}>
      {f ? f.draw() : <><rect width={30} height={20} fill="#132A55" /><text x={15} y={13} textAnchor="middle" fontSize={7} fill="#fff" fontFamily="Inter">{code}</text></>}
    </svg>
  );
};
