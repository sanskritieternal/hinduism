"""Record existing candidate references in Brahma's consort field; no new image jobs."""
import collection as c

d = c.read()
source = (c.ROOT / d['source']).read_text(encoding='utf-8').splitlines()
assert source[388].startswith('- **Associated goddesses:** Saraswati, Savitri, and Gayatri.')
profile = next(o for o in d['occurrences'] if o.get('id') == '0165-brahma' and o['source_line'] == 385)
added = 0
for name, ident in [('Saraswati', '0225-saraswati'), ('Savitri', '0264-savitri'), ('Gayatri', '0263-gayatri')]:
    target = c.entry(d, ident)
    assert target['name'] == name
    found = [o for o in d['occurrences'] if o['source_line'] == 389 and o['name'] == name]
    if found:
        assert len(found) == 1 and found[0].get('target') == ident
        continue
    d['occurrences'].append({
        'name': name, 'source_line': 389, 'headings': profile['headings'],
        'anchor': profile['anchor'], 'kind': 'associated deity cross-reference',
        'description': source[388], 'status': 'alias-of', 'target': ident,
        'reason': "Reference to this independently inventoried goddess, not a new image job or an equation among Saraswati/Savitri/Gayatri. Catalogue says equivalence/distinctness varies by tradition; her canonical candidate retains its own status."
    })
    added += 1
if added:
    d['occurrences'].sort(key=lambda o: o['source_line'])
    c.save(d)
c.tracker(d)
print(f'Brahma consort cross-references reconciled: {added} added; canonical jobs unchanged.')
