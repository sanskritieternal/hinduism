"""Reconcile the eight named catalogue companions against verified hierarchy artifacts."""
import hashlib
import json
from collections import Counter
from pathlib import Path

root = Path(__file__).resolve().parent
data = json.loads((root / 'deity_inventory.json').read_text(encoding='utf-8'))
source = (root / data['source']).read_text(encoding='utf-8').splitlines()
entries = [e for e in data['entries'] if 148 <= int(e['id'].split('-')[0]) <= 155]
names = ['Lalita', 'Vishakha', 'Chitra', 'Champakalata', 'Ranga Devi', 'Sudevi', 'Tungavidya', 'Indulekha']
assert len(entries) == 8
out = ['# Ashta Sakhi subgroup coverage audit', '',
       '22 October 2026. All eight individually named companions at catalogue367 have distinct verified images, exact submissions and saved-file reviews in their named source-hierarchy folders. The local catalogue order is retained. This subgroup reconciliation does not certify the unfinished whole collection or replace its final manual scope/exception audit.', '',
       '| ID | Source | Selected | Prompt | Final | Review |',
       '| --- | --- | --- | --- | --- | --- |']
finals = set()
for e, name in zip(entries, names, strict=True):
    assert e['name'] == name and e['source_line'] == 367 and e['status'] == 'verified'
    assert e['description'] == source[366] and f'**{name}**' in source[366]
    assert len(e['assessment']['checks']) == 13
    assert all(c.get('pass') or c.get('na') for c in e['assessment']['checks'])
    folder = (root / e['folder']).resolve()
    assert folder.is_relative_to(root) and folder.name == name.replace(' ', '-')
    assert 'Ashta-Bharyas-8-Queens-of-Krishna-And-Ashta-Sakhis' in folder.parts
    for key, kind in [('prompt', 'prompts'), ('final_image', 'images'), ('report', 'reports')]:
        p = (root / e[key]).resolve()
        assert p.is_file() and p.parent == folder / kind
    for suffix in ['full-master.txt', 'plan.json']:
        assert (folder / 'prompts' / f'{e["id"]}.{suffix}').is_file()
    v = e['assessment']['selected_version']
    chosen = next(a for a in e['attempts'] if a['version'] == v)
    checksum = hashlib.sha256((root / e['final_image']).read_bytes()).hexdigest()
    assert chosen['path'] == e['final_image'] and chosen['sha256'] == checksum and checksum not in finals
    finals.add(checksum)
    out.append(f'| {e["id"]} | 367 | v{v} | [Prompt]({e["prompt"]}) | [Final]({e["final_image"]}) | [Review]({e["report"]}) |')
radha = next(e for e in data['entries'] if e['id'] == '0147-srimati-radharani')
assert radha['status'] == 'verified'
assert any(o['source_line'] == 449 and o.get('target') == radha['id'] and o['status'] == 'alias-of' for o in data['occurrences'])
out += ['', 'Each selected Gaudiya presentation is documented in RADHA_ASHTA_SAKHI_RESEARCH.md and its own plan/report: Lalita tambula preparation; Vishakha messenger pause; Chitra water-bowl music; Champakalata forest gathering; Ranga Devi sandalwood preparation; Sudevi water-service preparation; Tungavidya two-gourd vina music; Indulekha chamara service with seated Radha.', '',
        'Named sacred-companion classifications are retained. Original physical hand maps, scene staging and contextual props are explicitly qualified where sources give roles and colours without a unique idol prescription. Source variants and inaccessible-page limitations are recorded, not silently merged. Rangadevi and Sudevi are distinct jobs despite their shared twin appearance. Source-supported resemblance is retained without substituting one image for both.', '',
        'Radha0147 remains a separate verified canonical entry; independent Radha449 aliases0147. Her participant appearance in Indulekha0155 is appropriate to the service composition and does not replace the canonical job. No additional unnamed companions, Gaura-lila personages or website-only names were added to this catalogue scope.', '',
        'Built-in generation/editing only, sequential calls. Chitra and Tungavidya selected v3; the other six Sakhis selected v2. All actual finals are1254x1254PNG below2000target without resizing. Full V7.1 archives/exact all19-section submissions/all versions/edit prompts/reviews are retained. Reports qualify concealed anatomy, numerical margin variations and exact instrument/contact limitations.', '',
        f'Whole working inventory totals: {dict(Counter(e["status"] for e in data["entries"]))}. No queued/generated/in-progress/blocked/needs-review record remains within these eight entries; whole collection remains incomplete.', '']
(root / 'ASHTA_SAKHI_COVERAGE_AUDIT.md').write_text('\n'.join(out), encoding='utf-8')
print('Ashta Sakhi subgroup audit passed: eight catalogue names, eight distinct verified finals, linked hierarchy artifacts present.')
