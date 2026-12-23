// E2A Graphics Engine V2 / Cycles: what the render core needs from Remotion when its modules run outside a composition (page.ts).
export const staticFile = (p: string) => `/pub/${p}`;
export const delayRender = () => 0;
export const continueRender = () => undefined;
export const useCurrentFrame = () => 0;
export const useVideoConfig = () => ({fps: 30, width: 1080, height: 1920, durationInFrames: 1});
export const AbsoluteFill = () => null;
