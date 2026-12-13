"""Append missing named members/alias dispositions without resetting live progress."""
import json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parent
path=ROOT/'deity_inventory.json'
data=json.loads(path.read_text(encoding='utf-8'))
lines=(ROOT/data['source']).read_text(encoding='utf-8').splitlines()

def headings_at(line):
    stack={}; anchor=''
    for raw in lines[:line]:
        am=re.match(r'<a id="([^"]+)"',raw)
        if am: anchor=am[1]
        hm=re.match(r'^(#{2,4}) (.+)',raw)
        if hm:
            level=len(hm[1])
            for depth in list(stack):
                if depth>=level: del stack[depth]
            stack[level]=hm[2]
    return list(stack.values()),anchor

def add(name,line,kind,reason):
    if any(r['name']==name for r in data['entries']): return
    heads,anchor=headings_at(line)
    parent=next((r for r in reversed(data['entries']) if r['source_line']<=line and r['headings'][:2]==heads[:2]),None)
    # Parent source section folders, with source profile identity retained.
    from collection import local
    def safe(t):
        m=re.match(r'(\d+)(?:\.(\d+))?\.?\s+(.+)',t)
        prefix=(f'{int(m[1]):02d}'+(f'.{int(m[2]):02d}' if m[2] else '')+'-') if m else ''
        text=m[3] if m else t
        text=re.sub('[^A-Za-z0-9.-]+','-',text.replace('&','And')).strip('-.')
        return prefix+text[:62].rstrip('-')
    slug=re.sub('[^A-Za-z0-9]+','-',name).strip('-')
    ident=f'{max(int(r["id"][:4]) for r in data["entries"])+1:04d}-{slug.lower()}'
    r=dict(id=ident,name=name,source_line=line,headings=heads,anchor=anchor,kind=kind,description=lines[line-1],canonical_key=name.lower()+'|supplement',status='queued',reason=reason,folder='output/'+'/'.join([safe(h) for h in heads]+[slug]))
    data['entries'].append(r); data['occurrences'].append(dict(r))

add('Siddhi',727,'Ganesha-family goddess','Named in a source-qualified marriage tradition; research the selected depiction, not a universal genealogy.')
add('Buddhi',727,'Ganesha-family goddess','Named in a source-qualified marriage tradition; keep distinct from abstract term or invented universal family.')
add('Riddhi',727,'Ganesha-family goddess','Named in a source-qualified marriage tradition; do not conflate automatically with Siddhi.')
add('Devasena',796,'goddess','Named Kartikeya consort in prominent Tamil tradition.')
add('Valli',796,'goddess','Named Kartikeya consort in prominent Tamil tradition.')
add('Amritavalli',796,'source-specific divine figure','Named in qualified origin narrative; source verification required before form plan.')
add('Sundaravalli',796,'source-specific divine figure','Named in qualified origin narrative; source verification required before form plan.')
add('Revati',463,'sacred narrative figure','Named wife of Balarama; retain proper narrative identity.')
add('Anjana',992,'sacred narrative figure','Named mother of Hanuman; source-check appropriate depiction.')
add('Aruna',1073,'divine charioteer','Named son of Vinata and charioteer of Surya, not merely a generic attendant.')
add('Kamadhenu',1074,'sacred bovine form','Source explicitly allows identity with Surabhi in some contexts but requires distinction where narrative does.')
add('Kameshvara',689,'Sri Vidya Shiva form','Named Shiva form associated with Lalita; distinguish from generic Shiva.')
add('Shachi',1208,'goddess','Named Indra consort in reference matrix; separate narrative treatment from Matrika Indrani when iconography differs.')

# Record aliases as contextual references, not additional image jobs.
for i,line in enumerate(lines,1):
    m=re.match(r'- \*\*(Other Names|Epithets):\*\* (.+)',line)
    if not m: continue
    heads,anchor=headings_at(i)
    candidates=[r for r in data['entries'] if r['source_line']<=i and r['headings'][:2]==heads[:2]]
    if not candidates: continue
    target=candidates[0]
    for name in m[2].rstrip('.').split(','):
        name=name.strip()
        if not name or any(r['source_line']==i and r['name']==name for r in data['occurrences']): continue
        data['occurrences'].append(dict(name=name,source_line=i,headings=heads,anchor=anchor,kind='contextual epithet',description=line,status='alias-of',target=target['id'],reason='Explicit other-name/epithet field for this source profile; distinct named forms elsewhere retain their own records.'))

data['entries'].sort(key=lambda r:(r['source_line'],int(r['id'][:4])))
data['occurrences'].sort(key=lambda r:r['source_line'])
data['inventory_version']=2
data['coverage_policy']='All explicit named profile/list/table candidates and embedded enumerations in substantive sections, supplemented with named divine family members and contextual epithet mappings. Repeated sections 12–16 do not create duplicate jobs; a newly named figure in their context is added explicitly. Incidental narrative humans are participants rather than automatic independent deity jobs. Exact form research and final manual coverage reconciliation remain mandatory.'
path.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
from collection import tracker
tracker(data)
print(f'{len(data["entries"])} canonical candidates; {len(data["occurrences"])} occurrences. Live progress preserved.')
