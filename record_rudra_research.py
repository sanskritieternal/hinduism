"""Record an explicit unresolved research outcome without changing source inputs."""
from pathlib import Path
import collection

data=collection.read()
ids=['0052-kapali','0053-pingala','0054-bhima','0055-virupaksha','0056-vilohita','0057-shasta','0058-ajapada','0059-ahirbudhnya','0060-shambhu','0061-chanda','0062-bhava']
for ident in ids:
    row=collection.entry(data,ident)
    if row.get('attempts') or row['status'] not in ('queued','blocked'):
        raise ValueError('Existing image work must not be replaced: '+ident)
for ident in ids:
    row=collection.entry(data,ident)
    reason='Individual iconographic prescription/identified traditional image for this exact Puranic Rudra enumeration not securely established; see RUDRA_ENUMERATION_RESEARCH.md.'
    if ident in ('0057-shasta','0060-shambhu'):
        reason+=' Relevant Sanskrit recension/name reading also unresolved.'
    report=collection.local(row['folder'])/'reports'/f'{ident}.md'
    report.parent.mkdir(parents=True,exist_ok=True)
    note=Path('RUDRA_ENUMERATION_RESEARCH.md')
    import os
    link=os.path.relpath(collection.ROOT/note,report.parent).replace('\\','/')
    body=f'# {ident}: {row["name"]}\n\nStatus: **blocked — research**.\n\nCatalogue source line: {row["source_line"]}.\n\n{reason}\n\n[Research evidence and exact missing information]({link})\n\nNo image generated; no visual verification or completion claimed.\n'
    if report.exists() and report.read_text(encoding='utf-8')!=body:
        raise ValueError('Would overwrite different report: '+str(report))
    report.write_text(body,encoding='utf-8')
    row.update(status='blocked',reason=reason,report=str(report.relative_to(collection.ROOT)).replace('\\','/'))
collection.save(data)
collection.tracker(data)
print('11 unresolved Rudra candidates recorded; no source files changed or images invented.')
