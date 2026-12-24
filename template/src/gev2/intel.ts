// E2A Graphics Engine V2: types of the tactical intelligence files (tools/gev2/tactics/intel.py -> <play>.intel.json).
// Times are PLAY seconds, points are play metres [x, y]. Cameras, effects, titles and quality control all read the same events, so a
// graphic can only say what the geometry of the play says.
export type IntelType =
  | 'advantage' | 'open_lane' | 'passing_window' | 'open_shooter' | 'contested_catch' | 'closeout' | 'help_commit' | 'switch' | 'rotation'
  | 'double_team' | 'mismatch' | 'superiority' | 'screen_impact' | 'ball_side' | 'empty_corner' | 'weak_side_focus' | 'free_space'
  | 'decision' | 'breakdown';
export type IntelEvent = {
  id: string; type: IntelType; t0: number; t1: number; players: string[];
  /** measured geometry of the event, see TACTICS_V2.md for the fields of every type */
  geometry: any;
  /** 0..1: how strong the event is */
  score: number;
  /** full sentence and short caption, both in English and both computed */
  text: string; short: string; how: string;
  [k: string]: any;
};
export type Intel = {play: string; duration: number; generated_by?: string; units?: string; events: IntelEvent[]};
