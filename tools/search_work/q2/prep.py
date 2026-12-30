import json,pathlib
R=pathlib.Path(__file__).resolve().parents[3]; S=pathlib.Path(__file__).resolve().parent
ch=json.loads((R/'redesign/data/chapters.json').read_text())['videos']
tr={v['id']:v for v in json.loads((R/'redesign/data/transcripts.json').read_text())['videos']}
parts=[]
for vid,cs in ch.items():
    for n,c in enumerate(cs,1):
        if c['kind']=='housekeeping': continue
        pos=c.get('pos'); 
        if pos is None:
            pos=0
            for m in tr[vid]['marks']:
                if m[1]<=c.get('p',c['s']): pos=m[0]
        parts.append({'id':f'{vid}#{n}','video':tr[vid]['title'],'kind':c['kind'],'cont':bool(c.get('cont')),'label':c['label'],'summary':c['summary'],'subjects':c['subjects'],'opening':' '.join(tr[vid]['text'][pos:pos+3000].split()[:220]),'mins':round((c['e']-c.get('p',c['s']))/60,1)})
print(len(parts))
NB=16; per=-(-len(parts)//NB)
for b in range(NB):
    its=parts[b*per:(b+1)*per]; out=[f"{len(its)} parts. Answer for every one.\n"]
    for p in its:
        out.append(f"=== {p['id']} ===\nVIDEO: {p['video']}\nKIND: {p['kind']}{' (carries on from the part before)' if p['cont'] else ''} | LENGTH: {p['mins']} minutes\nLABEL: {p['label']}\nSUMMARY: {p['summary']}\nSUBJECTS: {', '.join(p['subjects'])}\nOPENING (captions from where play starts): {p['opening']}\n")
    (S/f'gen-{b+1:02d}.txt').write_text('\n'.join(out)); print(b+1,len(its),sum(len(x.split()) for x in out))
# the list for the nominators
lines=[f"{p['id']} | {p['label']} | {', '.join(p['subjects'])} | {p['summary'][:170]}" for p in parts]
(S/'parts-list.txt').write_text('\n'.join(lines)+'\n'); print('list words',sum(len(l.split()) for l in lines))
qs=[x['q'] for x in json.loads((R/'tools/data/search_key.json').read_text())['questions']]
for b in range(4):
    (S/f'nom-{b+1}.txt').write_text('\n'.join(qs[b*13:(b+1)*13])+'\n')
