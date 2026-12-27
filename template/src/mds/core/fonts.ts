// MDS v1 — loads the E2A local fonts once (OFL files in public/fonts/e2a + legacy Anton/Inter).
// Import this module from any MDS composition root; @remotion/fonts waits for the files before rendering.
import {loadFont} from '@remotion/fonts';
import {staticFile} from 'remotion';

const F = (f: string) => staticFile(`fonts/e2a/${f}`);
let loaded = false;
export const loadMdsFonts = () => {
  if (loaded) return;
  loaded = true;
  loadFont({family: 'Barlow Condensed', url: F('BarlowCondensed-600.woff2'), weight: '600'});
  loadFont({family: 'Barlow Condensed', url: F('BarlowCondensed-700.woff2'), weight: '700'});
  loadFont({family: 'Barlow Condensed', url: F('BarlowCondensed-800.woff2'), weight: '800'});
  loadFont({family: 'Barlow Semi Condensed', url: F('BarlowSemiCondensed-500.woff2'), weight: '500'});
  loadFont({family: 'Barlow Semi Condensed', url: F('BarlowSemiCondensed-600.woff2'), weight: '600'});
  loadFont({family: 'Barlow Semi Condensed', url: F('BarlowSemiCondensed-700.woff2'), weight: '700'});
  loadFont({family: 'Inter Tight', url: F('InterTight-var.woff2'), weight: '100 900'});
  loadFont({family: 'Archivo Black', url: F('ArchivoBlack-400.woff2'), weight: '400'});
  loadFont({family: 'Anton', url: staticFile('anton.woff2'), weight: '400'});
  loadFont({family: 'Inter', url: staticFile('inter.woff2'), weight: '100 900'});
};
loadMdsFonts();
