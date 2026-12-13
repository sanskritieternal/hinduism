"""Record explicit source-profile aliases and audit the two independent portraits."""
import hashlib
import re
import struct
from collections import Counter
from datetime import datetime, timedelta, timezone
import collection as c

d = c.read()
lines = (c.ROOT / d['source']).read_text(encoding='utf-8').splitlines()
assert hashlib.sha256((c.ROOT / d['source']).read_bytes()).hexdigest().upper() == d['sha256'].upper()
profiles = [('0071-rama', 416, 418, 'rama'), ('0175-sita', 426, 428, 'sita')]
added = 0
for ident, profile_line, alias_line, anchor in profiles:
    e = c.entry(d, ident)
    assert lines[profile_line - 1] == f'#### {e["name"]}'
    occurrence = next(o for o in d['occurrences'] if o['source_line'] == profile_line and o['name'] == e['name'])
    assert (occurrence.get('id') or occurrence.get('target')) == ident
    raw = lines[alias_line - 1].split('**Name:** ', 1)[1]
    main, others = raw.split('; also ', 1)
    names = main.split(' — ') + [n.strip() for n in others.rstrip('.').split(',')]
    assert len(names) == 5
    for name in names:
        matches = [o for o in d['occurrences'] if o['source_line'] == alias_line and o['name'] == name]
        if matches:
            assert len(matches) == 1 and matches[0].get('target') == ident
            continue
        d['occurrences'].append({
            'name': name, 'source_line': alias_line, 'headings': occurrence['headings'],
            'anchor': anchor, 'kind': 'explicit source-profile name alias',
            'description': lines[alias_line - 1], 'status': 'alias-of', 'target': ident,
            'reason': 'Explicit name/transliteration/other-name field in this Rama or Sita profile; same selected identity, no distinct iconographic form specified here. Separate named forms elsewhere retain their own records.'
        })
        added += 1
if added:
    d['occurrences'].sort(key=lambda o: o['source_line'])
    c.save(d)
c.tracker(d)
master = (c.ROOT / 'Divine_Fantasy_Anime_Master_Prompt_V7.1.txt').read_text(encoding='utf-8')
stamp = datetime.now(timezone(timedelta(hours=5, minutes=30))).isoformat(timespec='seconds')
out = ['# Rama and Sita principal-profile coverage audit', '', f'Audit timestamp: {stamp} (Asia/Calcutta).', '',
       'Scope: the two independent named principal profiles416/426 and their explicit name fields418/428. This does not claim independent portraits of every contextual relative or every Ramayana scene/version, and does not certify the unfinished whole collection.', '',
       '| Source profile | Canonical identity | Status | Prompt | Selected image | Review |', '| --- | --- | --- | --- | --- | --- |']
hashes = set()
for ident, profile_line, alias_line, anchor in profiles:
    e = c.entry(d, ident)
    assert e['status'] == 'verified' and len(e['assessment']['checks']) == 13
    assert all(q.get('pass') or q.get('na') for q in e['assessment']['checks'])
    folder = c.local(e['folder'])
    for field, kind in [('prompt', 'prompts'), ('final_image', 'images'), ('report', 'reports')]:
        p = c.local(e[field])
        assert p.is_file() and p.parent == folder / kind
    full = (folder / 'prompts' / f'{ident}.full-master.txt').read_text(encoding='utf-8')
    assert all(c.section(full, n) == c.section(master, n) for n in range(2, 20))
    prompt = c.local(e['prompt']).read_text(encoding='utf-8')
    assert len(prompt) <= 32000 and all(re.search(rf'(?m)^## {n}\. ', prompt) for n in range(1, 20))
    assert (folder / 'prompts' / f'{ident}.plan.json').is_file()
    selected = next(a for a in e['attempts'] if a['version'] == e['assessment']['selected_version'])
    assert selected['path'] == e['final_image']
    for attempt in e['attempts']:
        b = c.local(attempt['path']).read_bytes()
        assert b[:8] == b'\x89PNG\r\n\x1a\n'
        w, h = struct.unpack('>II', b[16:24])
        assert (w, h) == (attempt['width'], attempt['height']) and w == h
        assert hashlib.sha256(b).hexdigest() == attempt['sha256']
    assert selected['sha256'] not in hashes
    hashes.add(selected['sha256'])
    report = c.local(e['report'])
    t = report.read_text(encoding='utf-8')
    assert 'Status: **verified**' in t
    for link in re.findall(r'\]\(([^)]+)\)', t):
        if not link.startswith(('http:', 'https:', '#')):
            assert (report.parent / link).resolve().is_file(), (ident, link)
    out.append(f'| {profile_line} | {ident} | verified v{selected["version"]} | [Prompt]({e["prompt"]}) | [Final]({e["final_image"]}) | [Review]({e["report"]}) |')
out += ['', '## Explicit aliases', '', '| Source | Name | Canonical mapping |', '| --- | --- | --- |']
for ident, profile_line, alias_line, anchor in profiles:
    aliases = [o for o in d['occurrences'] if o['source_line'] == alias_line]
    assert len(aliases) == 5 and all(o['status'] == 'alias-of' and o.get('target') == ident and o.get('reason') for o in aliases)
    for o in aliases:
        out.append(f'| {alias_line} | {o["name"]} | {ident} |')
out += ['', 'Rama416 is an existing occurrence alias to0071Rama234: a verified two-armed bow/arrow princely form. Its canonical earlier Vishnu/Dashavatara folder is retained, no second Rama image folder created. Sita426 retains her own independent named folder under2.4. Her left-lotus/right-relaxed two-arm standing type uses qualified museum evidence and original modest opaque wardrobe/scene completion, not a literal unqualified sculpture attribution, four-arm Lakshmi substitution or a claim that one consort mention finishes her image.', '',
        'Both selected files are actual1254x1254PNG below2000target without resizing. Full V7.1 archives/exact all19-section submissions/versions/edits/reviews retained. Reports distinguish intended anatomy from natural concealment; Sita has one foot naturally concealed by sari. This script checks records/files/hashes/links, not a new automatic visual assessment.', '',
        'Narrative relatives and sites are context here, not automatically claimed independently depicted. Earth-emergence, ordeals, exile and later-life variants have not been collapsed into this original standalone portrait. Final whole-catalogue manual reconciliation remains pending.', '',
        'Whole inventory at timestamp: ' + str(dict(Counter(e['status'] for e in d['entries']))) + '. Collection remains incomplete.', '']
c.local('RAMA_SITA_COVERAGE_AUDIT.md').write_text('\n'.join(out), encoding='utf-8')
print(f'Rama/Sita principal-profile audit passed; {added} explicit name aliases added, two independent verified finals retained, canonical job count unchanged.')
