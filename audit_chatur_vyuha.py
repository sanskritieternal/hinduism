"""Reconcile the four named source candidates with their chosen depiction records."""
import json
from pathlib import Path
from collections import Counter

root = Path(__file__).resolve().parent
data = json.loads((root / 'deity_inventory.json').read_text(encoding='utf-8'))
source = (root / data['source']).read_text(encoding='utf-8').splitlines()
entries = [e for e in data['entries'] if e.get('anchor') == 'the-four-chatur-vyuha-emanations']
assert len(entries) == 4
out = ['# Chatur Vyuha subgroup coverage audit', '',
       '22 October 2026. All four named primary emanation candidates at catalogue328 have verified records. This source/file reconciliation does not replace saved-image visual reviews or certify the unfinished whole collection.', '',
       'Selected named scheme: SattvataSamhita5.9-18 as summarized in G.V.Tagare scholarly Bhagavata appendix. Source gives colors/garments/attribute sets; exact laterality/pose/setting are explicitly qualified coherent artistic choices in each plan/report. Direct Sanskrit physical-hand prescription was not claimed. See CHATUR_VYUHA_RESEARCH.md.', '',
       '| ID | Source line | Status | Selected | Prompt | Final | Review |',
       '| --- | --- | --- | --- | --- | --- | --- |']
for e in entries:
    assert e['status'] == 'verified' and e['source_line'] == 328
    assert e['description'] == source[327]
    assert e['id'].split('-', 1)[1].title() in source[327]
    assert len(e['assessment']['checks']) == 13
    assert all(c.get('pass') or c.get('na') for c in e['assessment']['checks'])
    for key in ('prompt', 'final_image', 'report'):
        p = (root / e[key]).resolve()
        assert p.is_relative_to(root) and p.is_file(), (e['id'], key)
    assert (root / e['folder'] / 'prompts' / (e['id'] + '.full-master.txt')).is_file()
    v = e['assessment']['selected_version']
    assert next(a for a in e['attempts'] if a['version'] == v)['path'] == e['final_image']
    out.append(f'| {e["id"]} | 328 | verified | v{v} | [Prompt]({e["prompt"]}) | [Final]({e["final_image"]}) | [Review]({e["report"]}) |')
out += ['', 'All four are separate depictions: moonwhite/yellow Vasudeva with disc/mace; red/blue Sankarshana with plough/pestle; sungold/red Pradyumna with bow/arrows; collyriumdark/white Aniruddha with sword/club. Each also has conch/abhaya. These materially differ from the sapphire-blue four-held-emblem namesakes0102-0105; no duplicate image was substituted merely from name equality.', '',
        'Built-in generation/edit only, sequential calls, selectedv2 for each. Actual1254x1254PNG below2000target without resizing. Full archives/exact condensed submissions/edits/versions/reviews retained in source-hierarchy deity folders. Individual reports qualify concealed anatomy and minor pose/framing variations.', '',
        f'Whole working inventory totals: {dict(Counter(e["status"] for e in data["entries"]))}. No unresolved entry in this subgroup; whole collection remains incomplete, including final manual scope and exception reconciliation.', '']
(root / 'CHATUR_VYUHA_COVERAGE_AUDIT.md').write_text('\n'.join(out), encoding='utf-8')
print('Chatur Vyuha subgroup audit passed: four source candidates, four verified records, linked artifacts present.')
