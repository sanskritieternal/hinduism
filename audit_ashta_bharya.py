"""Reconcile the eight principal queens with saved verified artifacts; no inventory mutation."""
import hashlib
import json
from collections import Counter
from pathlib import Path

root = Path(__file__).resolve().parent
data = json.loads((root / 'deity_inventory.json').read_text(encoding='utf-8'))
source = (root / data['source']).read_text(encoding='utf-8').splitlines()
entries = [e for e in data['entries'] if 357 <= e['source_line'] <= 364]
assert len(entries) == 8
names = ['Rukmini', 'Satyabhama', 'Jambavati', 'Kalindi', 'Mitravinda', 'Nagnajiti', 'Bhadra', 'Lakshmana']
out = ['# Eight principal queens: coverage audit', '',
       '22 October 2026. All eight named principal queens at catalogue lines 357–364 have distinct verified images and concrete saved-file reviews. This subgroup audit does not certify the unfinished whole collection or resolve its final manual inventory audit.', '',
       '| ID | Source line | Selected | Prompt | Final image | Review |',
       '| --- | --- | --- | --- | --- | --- |']
finals = set()
for e, name, line in zip(entries, names, range(357, 365), strict=True):
    assert e['status'] == 'verified' and e['source_line'] == line
    assert e['description'] == source[line - 1] and name in source[line - 1]
    assert len(e['assessment']['checks']) == 13
    assert all(c.get('pass') or c.get('na') for c in e['assessment']['checks'])
    folder = (root / e['folder']).resolve()
    assert folder.is_relative_to(root) and folder.name == name
    assert 'Ashta-Bharyas-8-Queens-of-Krishna-And-Ashta-Sakhis' in folder.parts
    for key, subfolder in [('prompt', 'prompts'), ('final_image', 'images'), ('report', 'reports')]:
        p = (root / e[key]).resolve()
        assert p.is_file() and p.parent == folder / subfolder, (e['id'], key)
    assert (folder / 'prompts' / (e['id'] + '.full-master.txt')).is_file()
    assert (folder / 'prompts' / (e['id'] + '.plan.json')).is_file()
    version = e['assessment']['selected_version']
    chosen = next(a for a in e['attempts'] if a['version'] == version)
    assert chosen['path'] == e['final_image']
    checksum = hashlib.sha256((root / e['final_image']).read_bytes()).hexdigest()
    assert checksum == chosen['sha256'] and checksum not in finals
    finals.add(checksum)
    out.append(f'| {e["id"]} | {line} | v{version} | [Prompt]({e["prompt"]}) | [Final]({e["final_image"]}) | [Review]({e["report"]}) |')
out += ['', 'Sources and selected presentations are qualified in ASHTA_BHARYA_RESEARCH.md and each plan/report: Rukmini documented flower-consort variant; Satyabhama archery specifically in the Padaratnavali textual variant; Jambavati original prayer portrait; Kalindi pre-marriage Yamuna-bank tapas; Mitravinda original hopeful preparatory bridal portrait; Nagnajiti original prayerful Kosala princess; Bhadra original seated devotional queen; Lakshmana bridal entrance with the explicitly described gold-and-jewel necklace, silk, belt, ankle bells and hair wreath.', '',
        'Original visual completion is identified wherever sources do not prescribe a unique physical icon, exact hand map, colour or setting. Nagnajiti/Satya is distinct from Satyabhama; Lakshmana is the feminine Madra princess. Later Kurma-mounted Mata Yamuna0458 remains a distinct queued form requiring research, not silently aliased to Kalindi0142.', '',
        'Built-in generation/edit only, sequential calls. Kalindi passed v1; the other seven selected v2. All actual finals are 1254 × 1254 PNG, below the requested 2000 × 2000 target; no resizing or mislabeling. Full V7.1 archives, exact condensed submissions, all versions/edit prompts and reports are retained in source-hierarchy named folders. Individual reviews record concealed anatomy and actual framing limitations.', '',
        f'Whole inventory totals at this checkpoint: {dict(Counter(e["status"] for e in data["entries"]))}. Next queued:0147 Srimati Radharani. Ashta Sakhis and the remaining catalogue are not completed by this subgroup audit.', '']
(root / 'ASHTA_BHARYA_COVERAGE_AUDIT.md').write_text('\n'.join(out), encoding='utf-8')
print('Principal queens subgroup audit passed: eight source entries, eight distinct verified finals, named hierarchy artifacts present.')
