"""Read-only inventory/artifact reconciliation for the fourteen source rows."""
import collections
import hashlib
import json
import re
from pathlib import Path

root = Path(__file__).resolve().parent
data = json.loads((root / 'deity_inventory.json').read_text(encoding='utf-8'))
catalogue = root / data['source']
assert hashlib.sha256(catalogue.read_bytes()).hexdigest().upper() == data['sha256'].upper()
lines = catalogue.read_text(encoding='utf-8').splitlines()
current = {e['id']: e for e in data['entries']}
rows = [o for o in data['occurrences'] if o.get('anchor') == 'the-14-manvantara-avatars-of-vishnu']
assert len(rows) == 14
assert [o['source_line'] for o in rows] == list(range(336, 350))
out = ['# Manvantara avatar subgroup coverage audit', '',
       '22 October 2026. Reconciles all fourteen explicit catalogue rows336-349 with current canonical records and files. This does not certify the unfinished whole collection or replace saved-image visual reviews.', '',
       '| Epoch | Source name | Line | Disposition | Canonical ID | Prompt | Final | Review |',
       '| --- | --- | --- | --- | --- | --- | --- | --- |']
targets = []
for number, occurrence in enumerate(rows, 1):
    source = lines[occurrence['source_line'] - 1]
    assert source == occurrence['description']
    assert int(re.match(r'(\d+)\.', source).group(1)) == number
    assert re.search(r'\*\*(.*?)\*\*', source).group(1) == occurrence['name']
    candidate = current.get(occurrence.get('id'))
    if candidate is None:
        assert occurrence['status'] == 'alias-of'
        candidate = current[occurrence['target']]
        disposition = 'alias-of existing canonical depiction'
    elif candidate['status'] == 'covered-by':
        assert candidate['id'] == '0131-ajita' and candidate['target'] == '0065-kurma'
        assert candidate['reason']
        target = current[candidate['target']]
        assert all(candidate[k] == target[k] for k in ('folder', 'prompt', 'final_image', 'report'))
        candidate = target
        disposition = 'covered-by same selected tortoise form'
    else:
        disposition = 'separate verified depiction'
    assert candidate['status'] == 'verified'
    assert len(candidate['assessment']['checks']) == 13
    assert all(c.get('pass') or c.get('na') for c in candidate['assessment']['checks'])
    for key in ('prompt', 'final_image', 'report'):
        path = (root / candidate[key]).resolve()
        assert path.is_relative_to(root) and path.is_file(), (candidate['id'], key)
    assert (root / candidate['folder'] / 'prompts' / (candidate['id'] + '.full-master.txt')).is_file()
    selected = next(a for a in candidate['attempts'] if a['version'] == candidate['assessment']['selected_version'])
    assert selected['path'] == candidate['final_image']
    assert hashlib.sha256((root / selected['path']).read_bytes()).hexdigest() == selected['sha256']
    targets.append(candidate['id'])
    out.append(f'| {number} | {occurrence["name"]} | {occurrence["source_line"]} | {disposition} | {candidate["id"]} | [Prompt]({candidate["prompt"]}) | [Final]({candidate["final_image"]}) | [Review]({candidate["report"]}) |')
assert len(set(targets)) == 14
out += ['', 'All fourteen named rows map to fourteen distinct verified canonical images: eleven separately generated Manvantara depictions, Ajita to0065Kurma, Yajna to0083Yajna and Vamana to0068Vamana. No duplicate image job was created for an already selected identical form.', '',
        '- Yajna336: SB8.1.5/18 identify Akuti\'s son and first-Manvantara protector/Indra; existing0083plan uses same named identity and explicitly general Vishnu presentation. Saved selectedv2 reopened22October; source namesake context and artifacts checked. No full rescue battle claimed.',
        '- Vamana342: SB8.13.6 explicitly identifies Aditi/Kashyapa\'s dwarf avatara in this current epoch. Existing0068plan/selectedv2 is that youthful two-arm brahmachari with parasol/kamandalu before Trivikrama; saved image reopened22October. No giant-stride depiction substituted.',
        '- Ajita341: SB8.5.9-10 explicitly identifies Ajita\'s tortoise form carrying Mandara, matching0065chosen support moment and8.7.8-9. Saved0065v2 reopened in preceding checkpoint; canonical report addendum retains source proof and limits. Not a claim every wider churning action is illustrated.',
        '- Future epochs8-14 retain prospective cosmological qualification. Exact physical icons are not prescribed in the consulted verses; each plan/report distinguishes textual identity/role from original general Vishnu presentation/scene. Rishabha0133 is Ayushman/Ambudhara\'s future son, distinct from0084Nabhi/Merudevi\'s son. Vishvaksena0134 is the future avatara, distinct from0184ritual guardian; Shambhu is that epoch\'s Indra per8.13.22, not Shiva.',
        '- Yogeshwara0137 uses general meditating Vishnu lotus/wheel presentation supported by publicly indexed Norton Simon institutional text; direct page403 and no source-image/full-page inspection falsely claimed. V3stacked palms individually inspected. Brihadbhanu0138v3corrects altar/tray margins; no invented exact ritual prescription.', '',
        'Primary identity references: [Yajna8.1.5](https://vedabase.io/en/library/sb/8/1/5/), [Yajna8.1.18](https://vedabase.io/en/library/sb/8/1/18/), [Ajita8.5.9](https://vedabase.io/en/library/sb/8/5/9/), [Ajita8.5.10](https://vedabase.io/en/library/sb/8/5/10/), [Vamana8.13.6](https://vedabase.io/en/library/sb/8/13/6/). Remaining individual sources, physical plans and observations linked in each report and MANVANTARA_AVATAR_RESEARCH.md.', '',
        'Built-in generation/edit only, sequential calls. Full archives/exact condensed all19-section submissions/edit prompts/versions/reviews retained in source-heading deity folders. Actual selected PNGs1254square, below2000target without resizing. Concealed anatomy and source-specific uncertainty qualified individually.', '',
        f'Whole working inventory totals at this checkpoint: {dict(collections.Counter(e["status"] for e in data["entries"]))}. No unresolved row in this subgroup. Whole collection remains incomplete, including all remaining queue/blocked/needs-review entries and final manual catalogue reconciliation.', '']
(root / 'MANVANTARA_COVERAGE_AUDIT.md').write_text('\n'.join(out), encoding='utf-8')
print('Manvantara subgroup audit passed:14 source rows,14distinct verified canonical targets,linked artifacts/hashes present.')
