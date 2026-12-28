// THE EUROPEAN WAY EP02 — content only (Luka Dončić). Photos: Wikimedia Commons, CC BY / CC BY-SA, verified one by one
// (see documentary/european-way/ep02/ASSETS.md + public/european-way-ep02/photos/PROVENANCE.json). Face boxes measured on the
// source files (px). Swap this file to make another episode with the same visual system.
import type {SeriesImage} from './ewSeries';

const D = 'european-way-ep02/';
export const EP02_NBA_MARK = `${D}logos/nba.png`;

export const IMG: Record<string, SeriesImage> = {
  // age 15, Real Madrid youth, 3 May 2014 (the closest freely licensed photo to his arrival at 13 in 2012)
  y2014: {src: `${D}photos/luka_2014_youth.jpg`, w: 1280, h: 889, face: [981, 268], faceH: 270, credit: 'Photo: Fotos Baloncesto (T. Novillo), CC BY-SA 2.0', caption: 'Real Madrid youth, May 2014'},
  // 30 April 2015, the day of his senior (Liga ACB) debut, age 16
  y2015: {src: `${D}photos/luka_2015_debut.jpg`, w: 640, h: 640, face: [245, 122], faceH: 130, credit: 'Photo: Roblowe2012, CC BY-SA 4.0', caption: 'Real Madrid, 30 Apr 2015'},
  // Real Madrid, 11 Dec 2016, age 17 (Liga ACB away game, Bilbao area photographer)
  y2016: {src: `${D}photos/luka_2016_el.jpg`, w: 960, h: 1230, face: [526, 225], faceH: 191, credit: 'Photo: Javier Mendia García, CC BY 2.0', caption: 'Real Madrid, Dec 2016'},
  // EuroLeague, Fenerbahçe vs Real Madrid, Istanbul, 1 Dec 2016, age 17 (wide: the young player on the big stage)
  el2016: {src: `${D}photos/luka_2016_el_istanbul.jpg`, w: 960, h: 1440, face: [512, 288], faceH: 72, credit: 'Photo: Sakhalinio, CC BY-SA 4.0', caption: 'EuroLeague, Istanbul, 1 Dec 2016'},
  // EuroBasket 2017 with Slovenia (gold), age 18
  y2017svn: {src: `${D}photos/luka_2017_svn.jpg`, w: 1280, h: 1923, face: [491, 961], faceH: 278, credit: 'Photo: Tuomas Vitikainen, CC BY-SA 4.0', caption: 'Slovenia, EuroBasket 2017'},
  // EuroLeague 2017-18 season (12 Oct 2017), age 18
  el1718: {src: `${D}photos/luka_rm.jpg`, w: 1920, h: 2560, face: [910, 825], faceH: 427, credit: 'Photo: Sakhalinio, CC BY-SA 4.0', caption: 'EuroLeague, Oct 2017'},
  el1718close: {src: `${D}photos/luka_rm2.jpg`, w: 1280, h: 1996, face: [632, 865], faceH: 776, credit: 'Photo: Sakhalinio, CC BY-SA 4.0', caption: 'EuroLeague, Oct 2017'},
  // Real Madrid's 2018 EuroLeague champions received at Madrid City Hall (Cibeles), 21 May 2018, the day after the final in
  // Belgrade. Team photo: no freely licensed photo of Luka himself lifting the trophy was found on Commons. 'face' = group centre.
  team2018: {src: `${D}photos/rm_2018_champions.jpg`, w: 960, h: 650, face: [480, 300], faceH: 30, credit: 'Photo: Diario de Madrid (Ayto. de Madrid), CC BY 4.0', caption: 'Real Madrid, EuroLeague champions, 21 May 2018'},
  // NBA rookie season, Dallas, 4 Dec 2018
  nba2018: {src: `${D}photos/luka_2018_nba.jpg`, w: 1280, h: 1184, face: [633, 178], faceH: 213, credit: 'Photo: Jappaji4, CC BY-SA 4.0', caption: 'Dallas, Dec 2018'},
};
