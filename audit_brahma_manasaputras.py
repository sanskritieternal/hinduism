"""Read-only inventory/artifact audit; writes its scoped Markdown evidence report."""
import hashlib
import json
import re
import struct
from collections import Counter
from datetime import datetime, timedelta, timezone
import collection as c

d = c.read()
lines = (c.ROOT / d['source']).read_text(encoding='utf-8').splitlines()
entries = {e['id']: e for e in d['entries']}
assert hashlib.sha256((c.ROOT / d['source']).read_bytes()).hexdigest().upper() == d['sha256'].upper()
assert lines[384] == '### 2.3 Lord Brahma'
assert lines[394] == '#### The Manasaputras (Mind-Born Sons & Prajapatis Created by Brahma)'
rows = [(385, 'Brahma', '0165-brahma', 'canonical principal portrait')]
named = []
for number in range(397, 408):
    match = re.match(r'\d+\. \*\*(.+?)\*\*', lines[number - 1])
    assert match, number
    for name in match[1].split(', '):
        occurrences = [o for o in d['occurrences'] if o['source_line'] == number and o['name'] == name]
        assert len(occurrences) == 1, (number, name)
        o = occurrences[0]
        ident = o.get('id') or o.get('target')
        assert ident in entries and entries[ident]['name'] == name
        assert o['description'] == lines[number - 1]
        disposition = 'existing canonical reference' if o.get('target') else 'canonical list portrait'
        if o.get('target'):
            assert o['status'] == 'alias-of' and o.get('reason')
        named.append(name)
        rows.append((number, name, ident, disposition))
assert len(named) == 14 and len(set(named)) == 14
assert len({r[2] for r in rows}) == 15
master = (c.ROOT / 'Divine_Fantasy_Anime_Master_Prompt_V7.1.txt').read_text(encoding='utf-8')
stamp = datetime.now(timezone(timedelta(hours=5, minutes=30))).isoformat(timespec='seconds')
out = ['# Brahma and Manasaputra principal/list subgroup audit', '',
       f'Audit timestamp: {stamp} (Asia/Calcutta).', '',
       'Scope: Brahma principal profile385 and the fourteen individually named sages at397-407. This is15distinct canonical images: ten new principal/list portraits0165-0174 plus the existing Narada and four Kumaras0075-0079. This does not certify the whole collection or finish the independently queued associated goddesses.', '',
       '| Source | Name | Canonical ID / disposition | Status | Prompt | Final | Review |',
       '| --- | --- | --- | --- | --- | --- | --- |']
hashes = set()
for number, name, ident, disposition in rows:
    e = entries[ident]
    assert e['status'] == 'verified', (ident, e['status'])
    assert len(e['assessment']['checks']) == 13
    assert all(check.get('pass') or check.get('na') for check in e['assessment']['checks'])
    folder = c.local(e['folder'])
    for key, child in [('prompt', 'prompts'), ('final_image', 'images'), ('report', 'reports')]:
        p = c.local(e[key])
        assert p.is_file() and p.parent == folder / child, (ident, key)
    full = (folder / 'prompts' / f'{ident}.full-master.txt').read_text(encoding='utf-8')
    for n in range(2, 20):
        assert c.section(full, n) == c.section(master, n), (ident, n)
    prompt = c.local(e['prompt']).read_text(encoding='utf-8')
    assert len(prompt) <= 32000
    assert all(re.search(rf'(?m)^## {n}\. ', prompt) for n in range(1, 20))
    assert (folder / 'prompts' / f'{ident}.plan.json').is_file()
    selected = next(a for a in e['attempts'] if a['version'] == e['assessment']['selected_version'])
    assert selected['path'] == e['final_image']
    for attempt in e['attempts']:
        p = c.local(attempt['path'])
        b = p.read_bytes()
        assert b[:8] == b'\x89PNG\r\n\x1a\n'
        w, h = struct.unpack('>II', b[16:24])
        assert (w, h) == (attempt['width'], attempt['height']) and w == h
        assert hashlib.sha256(b).hexdigest() == attempt['sha256']
    assert selected['sha256'] not in hashes
    hashes.add(selected['sha256'])
    report = c.local(e['report'])
    report_text = report.read_text(encoding='utf-8')
    assert 'Status: **verified**' in report_text
    for link in re.findall(r'\]\(([^)]+)\)', report_text):
        if not link.startswith(('http:', 'https:', '#')):
            assert (report.parent / link).resolve().is_file(), (ident, link)
    out.append(f'| {number} | {name} | {ident}; {disposition} | verified v{selected["version"]} | [Prompt]({e["prompt"]}) | [Final]({e["final_image"]}) | [Review]({e["report"]}) |')

aliases = [o for o in d['occurrences'] if o['source_line'] == 388]
expected_aliases = [n.strip() for n in lines[387].split('**Other Names:** ', 1)[1].rstrip('.').split(',')]
assert [o['name'] for o in aliases] == expected_aliases and len(aliases) == 7
assert all(o.get('target') == '0165-brahma' and o['status'] == 'alias-of' and o.get('reason') for o in aliases)
out += ['', '## Related fields and qualifications', '',
        '- Seven other-name epithets at388 explicitly map to Brahma0165 in this profile. Contextual Dhata/Prajapati names do not erase distinct profiles elsewhere.',
        '- Narada406 and the four individually named Kumaras407 reference already verified canonical portraits rather than duplicating images in a new folder. Their source lines250/248 and current artifacts/reports were checked. Kumaras remain four distinct child-sage images; modest wardrobe adaptation is disclosed in their reports.',
        '- Hamsa390 is the generic sacred swan/vahana association in this profile, represented in Brahma0165; it does not independently name a new individual here. Brahmaloka/Satyaloka391 are sacred locations, not additional humanoid jobs. Vedas/akshamala/kamandalu/sruk392 are objects, not extra characters.',
        '', '| Associated goddess389 | Independent candidate | Current status |', '| --- | --- | --- |']
for name, ident in [('Saraswati', '0225-saraswati'), ('Savitri', '0264-savitri'), ('Gayatri', '0263-gayatri')]:
    o = [o for o in d['occurrences'] if o['source_line'] == 389 and o['name'] == name]
    assert len(o) == 1 and o[0].get('target') == ident and o[0]['status'] == 'alias-of'
    out.append(f'| {name} | {ident} | {entries[ident]["status"]} |')
out += ['', 'The three goddess references are cross-references to independent existing jobs, not an equation among them. Their equivalence/distinctness remains qualified by tradition. Because they are pending, this report deliberately certifies only principal/list coverage, not every related identity in the entire Brahma profile.', '',
        'All15selected images are actual1254x1254PNG, below requested2000target without resizing. Reports preserve exact submissions/full V7.1 archives/all versions/edits and13concrete visual assessments. This script validates records, bytes, hashes and links; it is not a fresh automatic visual judgment of unseen anatomy. Current manual verification and source-vs-artistic-completion limits are in BRAHMA_AND_MANASAPUTRA_RESEARCH.md and individual reports.', '',
        'Whole inventory at this timestamp: ' + str(dict(Counter(e['status'] for e in d['entries']))) + '. Whole collection remains incomplete.', '']
c.local('BRAHMA_MANASAPUTRA_COVERAGE_AUDIT.md').write_text('\n'.join(out), encoding='utf-8')
print('Principal/list subgroup audit passed:15distinct verified canonical finals,7Brahma epithet aliases,5existing sage references,3separate pending goddess references retained.')
