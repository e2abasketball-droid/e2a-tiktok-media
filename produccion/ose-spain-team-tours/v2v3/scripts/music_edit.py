import numpy as np, soundfile as sf, json
x,sr=sf.read('/tmp/ose2/music/ref.wav')  # stereo 48k
OFF=3.442        # reel 0 = file 3.442 (onset, beat-aligned; owner asked 3-4 s)
SPL_OUT=38.360   # Section C downbeat after the mini-break
SPL_IN=45.270    # riser downbeat (new bass note)
END_REEL=float(__import__('os').environ.get('END_REEL','38.0'))
FADE=0.6
XF=0.040
a=int(OFF*sr); o=int(SPL_OUT*sr); i=int(SPL_IN*sr); xf=int(XF*sr)
p1=x[a:o+xf//2].copy(); p2=x[i-xf//2:].copy()
w=np.linspace(0,np.pi/2,xf)[:,None]
p1[-xf:]*=np.cos(w); p2[:xf]*=np.sin(w)
y=np.concatenate([p1[:-xf],p1[-xf:]+p2[:xf],p2[xf:]])
n=int(END_REEL*sr); y=y[:n]
f=int(FADE*sr); y[-f:]*=np.cos(np.linspace(0,np.pi/2,f))[:,None]**1.5
sf.write('/tmp/ose2/mix/music_edit.wav',y.astype(np.float32),sr,subtype='FLOAT')
r=lambda ft: round(ft-OFF,3) if ft<SPL_OUT else round((SPL_OUT-OFF)+(ft-SPL_IN),3)
markers={'source':'E2A_OSE_Music_Reference.wav (owner upload, md5 4d431c2a5675fedcbfbe771d49dba56b)',
 'edit':{'reel_zero_file_time':OFF,'splice':{'reel':round(SPL_OUT-OFF,3),'file_out':SPL_OUT,'file_in':SPL_IN,'crossfade_ms':XF*1000,'why':'phrase-aligned downbeat swap (Section C downbeat -> riser downbeat) so the file\'s own climax lands on the end card; only edit in the music'},
         'end':{'reel':END_REEL,'fade_s':FADE,'file_time_at_end':round(SPL_IN+(END_REEL-(SPL_OUT-OFF)),3),'why':'file has no natural ending; fade inside the climax bass decay'}},
 'markers_reel':{'first_onset_frame0':0.0,'intro_accent_1':r(4.748),'intro_accent_2':r(4.928),'intro_strong_hit':r(5.300),'crescendo_peak':r(5.6),'last_intro_onset':r(5.979),
   'drop_decay_start':r(6.0),'quiet_low_point':r(8.5),'BIG_HIT_section_B':r(8.812),'falling_sweep':[r(13.5),r(14.4)],'hit_B2':r(14.431),'strong_onset_B3':r(23.859),
   'build_before_break':[r(36.049),r(38.33)],'riser_start_after_splice':round(SPL_OUT-OFF,3),'CLIMAX_HIT':r(47.495),'bass_decay_end':r(48.5)},
 'tempo_bpm_approx':159.15,'beat_s':0.3773}
json.dump(markers,open('/tmp/ose2/mix/music_markers.json','w'),indent=1)
print(json.dumps(markers['markers_reel'],indent=0)); print('len',len(y)/sr)
