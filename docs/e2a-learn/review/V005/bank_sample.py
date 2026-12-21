import json,random,collections,sys
SEED=20261221
b=json.load(open('docs/e2a-learn/assessments/bank.json'))
Q=b['questions']; rnd=random.Random(SEED); sample=[]
for lv in ['L1','L2','L3']:
    items=[q for q in Q if q['level']==lv]; by=collections.defaultdict(list)
    for q in items: by[q['type']].append(q)
    pick=[]
    for t in sorted(by): pick.append(rnd.choice(by[t]))
    rest=[q for q in items if q not in pick]; rnd.shuffle(rest)
    pick+=rest[:20-len(pick)]
    sample+=pick
json.dump([q['id'] for q in sample],open(sys.argv[1] if len(sys.argv)>1 else 'bank_sample_ids.json','w'),indent=1)
print(len(sample),collections.Counter(q['type'] for q in sample),collections.Counter(q['review'] for q in sample))
with open('/tmp/bank_sample.txt','w') as f:
    for i,q in enumerate(sample):
        f.write(f"\n## {i+1}. {q['id']} [{q['level']} {q['type']} d{q['difficulty']} {q['review']}] media={q['media'].get('kind')}:{q['media'].get('ref')}\n")
        f.write(f"STEM: {q['stem']}\nCTX: {q.get('context')}\n")
        for o in q['options']:
            f.write(f"  {'*' if o.get('correct') else ' '} {o['id']}) {o['text']}  || {o.get('why','')[:220]}\n")
        if q['type']=='order': f.write(f"  ORDER: {q.get('answer_order') or q.get('order')}\n")
        f.write(f"EXPL: {q['explanation'][:400]}\nSRC: {q['source'][:300]}\n")
