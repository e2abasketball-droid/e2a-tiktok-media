import whisper, sys, json
m=whisper.load_model(sys.argv[1])
for f in sys.argv[2:]:
    r=m.transcribe(f, language='en', word_timestamps=True, temperature=0, condition_on_previous_text=False)
    print('=====',f)
    for s in r['segments']:
        print(f"[{s['start']:.2f}-{s['end']:.2f}] {s['text']}")
        print('   ', ' '.join(f"{w['word'].strip()}({w['start']:.2f}-{w['end']:.2f},{w['probability']:.2f})" for w in s['words']))
    json.dump(r, open(f+'.'+sys.argv[1]+'.json','w'))
