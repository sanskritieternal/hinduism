"""Audit only the nine catalogue rows372-380; no fresh image-quality claims."""
import collections
from datetime import datetime, timedelta, timezone
import hashlib
import re
import struct
import collection

d = collection.read()
source = collection.local(d['source'])
assert hashlib.sha256(source.read_bytes()).hexdigest() == d['sha256']
source_lines = source.read_text(encoding='utf-8').splitlines()
rows = [r for r in d['entries'] if 372 <= r['source_line'] <= 380]
assert len(rows) == 9
assert [r['source_line'] for r in rows] == list(range(372, 381))
assert [r['id'][:4] for r in rows] == [str(n).zfill(4) for n in range(156, 165)]
prefix = 'output/02-The-Trimurti/02.02-Lord-Vishnu/Major-Famous-Regional-And-Temple-Manifestations-of-Vishnu/'
selected_hashes = set()
table = []
for r in rows:
    assert source_lines[r['source_line'] - 1] == r['description']
    assert r['folder'].startswith(prefix)
    assert r['status'] in ['verified', 'needs-review']
    checks = r['assessment']['checks']
    assert len(checks) == 13
    if r['status'] == 'verified':
        assert all(c.get('pass') or c.get('na') for c in checks)
    else:
        assert any(not c.get('pass') and not c.get('na') for c in checks)
    for a in r['attempts']:
        content = collection.local(a['path']).read_bytes()
        assert content[:8] == b'\x89PNG\r\n\x1a\n'
        assert hashlib.sha256(content).hexdigest() == a['sha256']
        assert struct.unpack('>II', content[16:24]) == (a['width'], a['height'])
    selected = next(a for a in r['attempts'] if a['path'] == r['final_image'])
    assert selected['sha256'] not in selected_hashes
    selected_hashes.add(selected['sha256'])
    folder = collection.local(r['folder'])
    for suffix in ['txt', 'full-master.txt', 'plan.json']:
        assert (folder / 'prompts' / (r['id'] + '.' + suffix)).is_file()
    prompt = collection.local(r['prompt']).read_text(encoding='utf-8')
    assert len(prompt) <= 32000
    assert len(re.findall(r'(?m)^## \d+\. ', prompt)) == 19
    master = (collection.ROOT / 'Divine_Fantasy_Anime_Master_Prompt_V7.1.txt').read_text(encoding='utf-8')
    archive = (folder / 'prompts' / (r['id'] + '.full-master.txt')).read_text(encoding='utf-8')
    assert all(collection.section(archive, n) == collection.section(master, n) for n in range(2, 20))
    report = collection.local(r['report'])
    report_text = report.read_text(encoding='utf-8')
    assert 'Status: **' + r['status'] + '**' in report_text
    for link in re.findall(r'\]\(([^)]+)\)', report_text):
        if not link.startswith(('https://', 'http://', '#')):
            assert (report.parent / link).resolve().exists(), link
    table.append('| ' + ' | '.join([
        str(r['source_line']), r['id'], r['name'], r['status'],
        '[Selected v' + str(selected['version']) + '](' + r['final_image'] + ')',
        '[Prompt](' + r['prompt'] + ')', '[Review](' + r['report'] + ')'
    ]) + ' |')

totals = dict(collections.Counter(r['status'] for r in rows))
complete = all(r['status'] == 'verified' for r in rows)
unresolved = [r for r in rows if r['status'] != 'verified']
stamp = datetime.now(timezone(timedelta(hours=5, minutes=30))).isoformat(timespec='seconds')
out = [
    '# Regional Vishnu manifestations — coverage and artifact audit', '',
    'Generated: ' + stamp, '',
    'Scope: the nine explicit catalogue entries372-380 only. This checks authoritative records, files, version hashes, full-master permanent sections, submissions and report links. It relies on each saved visual assessment; it is not a new visual inspection of all older images or a whole-catalogue completion audit.', '',
    '**Subsection ' + ('COMPLETE' if complete else 'NOT COMPLETE') + ':** ' + str(totals.get('verified', 0)) + ' verified; ' + str(totals.get('needs-review', 0)) + ' needs-review. All nine rows have accounted records and artifacts, but unresolved review is not success.', '',
    '| Source line | ID | Name | Status | Image | Exact submission | Review |',
    '| --- | --- | --- | --- | --- | --- | --- |',
    *table, '',
    'Checks: all nine source descriptions exactly match the current catalogue; hierarchy paths stay in the regional subsection; selected hashes are distinct; all preserved image versions exist with matching PNG dimensions/hashes; each assessment has13rows; verified rows pass or explain N/A; needs-review retains failed rows; all exact submissions cover19sections within32000characters; full archiveSections2-19 unchanged; local report links resolve.', '',
    'Unresolved: ' + ('; '.join(r['id'] + ' selectedv' + str(r['assessment']['selected_version']) + ': ' + '; '.join(c['label'] + ' — ' + c['evidence'] for c in r['assessment']['checks'] if not c.get('pass') and not c.get('na')) for r in unresolved) if unresolved else 'none in this subsection.') + ' Do not regenerate automatically beyond the configured attempt limit or mark an entry verified by association with other entries.', '',
    'All selected images actual1254squarePNG; target2000unmet and no resizing. Distinct named temple/regional forms remain separate from generic namesakes; narrative participants do not automatically complete their independent catalogue candidates. Original scene/dress completion and source limitations are recorded in REGIONAL_VISHNU_RESEARCH.md and individual plans/reports.', '',
    'This subsection audit does not establish whole-collection completion. Reconcile the entire current catalogue, outstanding statuses and final manual coverage audit separately.', ''
]
(collection.ROOT / 'REGIONAL_VISHNU_COVERAGE_AUDIT.md').write_text('\n'.join(out), encoding='utf-8')
print({'regional_entries': len(rows), 'statuses': totals, 'subsection_complete': complete, 'artifact_checks': 'passed'})
