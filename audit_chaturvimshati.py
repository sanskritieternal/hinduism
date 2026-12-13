"""Reconcile this catalogue subgroup with current canonical artifact records; no mutations to inputs."""
import json,re
from pathlib import Path
from collections import Counter

root=Path(__file__).resolve().parent
data=json.loads((root/'deity_inventory.json').read_text(encoding='utf-8'))
lines=(root/data['source']).read_text(encoding='utf-8').splitlines()
anchor='the-24-keshava-murtis-chaturvimshati-murti'
entries=[e for e in data['entries'] if e.get('anchor')==anchor]
start=next(i for i,s in enumerate(lines) if '<a id="'+anchor+'"' in s)
end=next(i for i in range(start+1,len(lines)) if '<a id=' in lines[i])
rows=[]
for i in range(start,end):
    m=re.fullmatch(r'\| (\d+) \| (.+?) \| ([PSCG]{4}) \|',lines[i])
    if m: rows.append((i+1,int(m[1]),m[2],m[3]))
assert len(entries)==len(rows)
assert len({r[3] for r in rows})==len(rows)
out=['# Chaturvimshati catalogue coverage audit','','Current tracker/artifact reconciliation, 21 October 2026. This subgroup check does not certify the unfinished whole collection or replace the individual saved-image visual reviews.','',f'Source table contains {len(rows)} distinct rows and attribute permutations. Source codes alone are not physical-hand instructions; mapping evidence and any tradition differences are retained in each form plan/report and CHATURVIMSHATI_HAND_MAPPING_RESEARCH.md.','','| Source line | Form | Code | Canonical outcome | Prompt | Image | Review |','| --- | --- | --- | --- | --- | --- | --- |']
for line,number,name,code in rows:
    e=next(e for e in entries if e['source_line']==line)
    assert e['name']==name
    assert e['status'] in ('verified','covered-by')
    c=e
    if e['status']=='covered-by':
        c=next(x for x in data['entries'] if x['id']==e['target'])
        assert c['status']=='verified' and e['reason']
        assert e['folder']==c['folder'] and e['prompt']==c['prompt']
    for key in ('prompt','final_image','report'):
        p=(root/c[key]).resolve()
        assert p.is_relative_to(root) and p.is_file(),(e['id'],key)
    assert (root/c['folder']/'prompts'/(c['id']+'.full-master.txt')).is_file()
    assert all(check.get('pass') or check.get('na') for check in c['assessment']['checks'])
    outcome=e['status']+(' '+c['id'] if e['status']=='covered-by' else ' '+e['id'])
    out.append(f'| {line} | {name} | {code} | {outcome} | [Prompt]({c["prompt"]}) | [Final]({c["final_image"]}) | [Review]({c["report"]}) |')
counts=dict(Counter(e['status'] for e in entries))
out+=['',f'Outcomes: {counts}. No unresolved tracker entries in this subgroup.','', 'Janardana uses canonical0063Vishnu PCSG after saved-image/plan/prompt/report comparison and source agreement; its coverage reasoning is appended to that canonical report. No duplicate generation or second folder was created. All other distinct permutations retain separate images.','', 'Limits: images are actual1254squarePNG, below requested2000target; full master archives preserve Sections2-19, exact tool submissions are length-condensed. Per-image reports qualify natural concealment and minor artistic variations. The broad VERIFICATION_AUDIT.json separately checks truePNG/CRC/decompression/dimensions/hash, full archives, exact submissions and artifact links. This subgroup script verifies recorded outcomes and artifact existence, not anatomy by code or a fresh independent visual review.','']
(root/'CHATURVIMSHATI_COVERAGE_AUDIT.md').write_text('\n'.join(out),encoding='utf-8')
print(f'{len(rows)} catalogue rows reconciled: {counts}')
