import json,subprocess
meta=json.loads(subprocess.run(['python3','tactical/episodes/_gen-rebound-iq.py','--words','tactical/episodes/rebound-iq/rebound-iq-A.words.json','--voice','rebound-iq/voice-A.wav','--hook','A','--out','/tmp/reb/props-A.json'],capture_output=True,text=True,check=True).stdout)
ep=json.load(open('/tmp/reb/props-A.json'))['episode']
ready=json.load(open('tactical/plays/reb-ready.json'));late=json.load(open('tactical/plays/reb-late.json'))
ev={'video':'E2A_Rebounding_IQ_v1_master.mp4 (hook A)','duration_s':meta['duration'],'fps':30,'edit_events_s':meta['events'],
 'shots':[{'id':s['id'],'name':s['name'],'start_s':round(meta['cuts'][s['id']],3),'dur_s':meta['dur'][s['id']],'play':s['play'],
           'remap_local_to_play_s':s['remap'],'overlays3d':[o['type'] for o in s.get('ov3',[])],'screen':[o.get('text') or ' / '.join(o.get('lines',[])) or o['type'] for o in s.get('screen',[])]} for s in ep['shots']],
 'plays':{p['id']:{'marks':p['marks'],'ball':p['ball']} for p in (ready,late)},
 'ball_lifecycle':['HELD (shooter) 0-1.00','IN FLIGHT shot 1.00-2.05','RING CONTACT 2.05 (far-left side of the ring)','LOOSE rebound arc 2.05-2.67','SECURED two-hand catch at jump apex 2.67','CHIN 2.67-3.01','HELD landing 2.99+']}
D='/home/user/e2a-tiktok-media/produccion/rebound-iq/docs/'
json.dump(ev,open(D+'E2A_Rebounding_IQ_events.json','w'),indent=1)
sb=['# E2A Rebounding IQ: storyboard (v1, hook A, timecodes from the real take)\n','| # | Time | Shot | Play (play time) | Camera | Graphics |','|---|---|---|---|---|---|']
cam={'hook':'high 3/4 from behind the battle','rodman':'front, chest height','edge':'high 3/4 behind the shooter','read':'high wide, full flight','seal':'side-on close','attack':'side 3/4 -> close on the catch','diff':'same side camera, stacked (subtitles hidden, chips carry the words)','height':'close 3/4, freeze','iq':'close, freeze (subtitles hidden)'}
for i,s in enumerate(ev['shots'],1):
  rm=s['remap_local_to_play_s'];a=meta['cuts'][s['id']];b=a+s['dur_s']
  sb.append(f"| {i:02} | {a:.2f}-{b:.2f} | {s['name']} | {s['play']} ({rm[0][1]:.2f}->{rm[-1][1]:.2f}) | {cam[s['id']]} | {', '.join(x for x in s['screen'] if x)}; 3D: {', '.join(s['overlays3d'])} |")
sb.append('\nKey events (s): '+', '.join(f"{k} {v}" for k,v in meta['events'].items()))
sb.append('\nHook variants: B "STOP trying to outjump everyone." (+0.07 s), C "How did a six-foot-seven player dominate seven-footers?" (+1.14 s); everything after the hook is identical.')
open(D+'E2A_Rebounding_IQ_storyboard.md','w').write('\n'.join(sb)+'\n')
