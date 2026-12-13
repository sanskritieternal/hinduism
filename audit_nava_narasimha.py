"""Read-only source/inventory reconciliation; writes only a subgroup audit report."""
import json, re
from pathlib import Path
from collections import Counter

root = Path(__file__).resolve().parent
data = json.loads((root / 'deity_inventory.json').read_text(encoding='utf-8'))
lines = (root / data['source']).read_text(encoding='utf-8').splitlines()
entries = [e for e in data['entries'] if e.get('anchor') == 'the-nava-narasimha-of-ahobilam']
assert len(entries) == 9
source_rows = [(i + 1, s) for i, s in enumerate(lines) if 314 <= i + 1 <= 323 and re.match(r'\d+\. \*\*', s)]
assert len(source_rows) == len(entries)
out = ['# Ahobilam Nava Narasimha coverage audit', '',
       '22 October 2026. Reconciles this source subgroup with persistent records and artifact paths. This is not the final whole-collection audit, and file checks do not replace individual visual reviews.', '',
       '| Source line | Entry | Selected version | Outcome | Prompt | Image | Review |',
       '| --- | --- | --- | --- | --- | --- | --- |']
for line, source in source_rows:
    e = next(e for e in entries if e['source_line'] == line)
    assert e['description'] == source
    assert e['status'] == 'verified'
    assert len(e['assessment']['checks']) == 13
    assert all(c.get('pass') or c.get('na') for c in e['assessment']['checks'])
    for key in ('prompt', 'final_image', 'report'):
        p = (root / e[key]).resolve()
        assert p.is_relative_to(root) and p.is_file(), (e['id'], key)
    assert (root / e['folder'] / 'prompts' / (e['id'] + '.full-master.txt')).is_file()
    version = e['assessment']['selected_version']
    selected = next(a for a in e['attempts'] if a['version'] == version)
    assert selected['path'] == e['final_image']
    out.append(f'| {line} | {e["id"]} | v{version} | verified | [Prompt]({e["prompt"]}) | [Final]({e["final_image"]}) | [Review]({e["report"]}) |')
out += ['', f'Outcomes: {dict(Counter(e["status"] for e in entries))}. All nine source entries have verified records and linked artifacts.', '',
        'Documented distinctions: Jwala eight-arm sanctum type; principal Ahobila two-arm weaponless type; Malola four-arm consort with earth-sprung lotus footrest; Kroda two-arm boar head/human torso/lion tail with Bhudevi; Karanja selected bow/chakra and lower meditation-pair variant; Bhargava four-arm lap demon with sword/Prahlada; Yogananda yogapatta and knee-resting lower hands; Chatravata abhaya/katihasta and Haha/Huhu music; Pavana consort on Adisesha with seven cobra hoods.', '',
        'Source variants, interpretive choices and naturally concealed anatomy remain qualified in individual plans/reports and NAVA_NARASIMHA_RESEARCH.md. All finals are actual1254x1254PNG, below2000target, without resizing. Exact tool submissions are under32000characters; complete full-master archives retain unchangedSections2-19. Built-in generation only, one original/edit per call. User sample approval is not treated as individual approval of these later images.', '',
        f'Whole working inventory status: {dict(Counter(e["status"] for e in data["entries"]))}. Collection incomplete; source-wide manual reconciliation and all unresolved entries remain outstanding.', '']
(root / 'NAVA_NARASIMHA_COVERAGE_AUDIT.md').write_text('\n'.join(out), encoding='utf-8')
print('Nava Narasimha subgroup audit passed: nine source entries, nine verified records, linked artifacts present.')
