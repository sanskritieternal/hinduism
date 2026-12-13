"""Read-only image/prompt/link verification; writes an interim audit document."""
import collections, hashlib, json, re, struct, zlib
from datetime import datetime, timedelta, timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parent
data=json.loads((ROOT/'deity_inventory.json').read_text(encoding='utf-8'))
marker='## 2. PERMANENT ART STYLE'
master_files={
    'V7.1': ROOT/'Divine_Fantasy_Anime_Master_Prompt_V7.1.txt',
    'V8.0': ROOT/'Divine_Fantasy_Anime_Master_Prompt_V8.0.txt',
}
master_hashes={
    'V7.1': '4C202BF7AC919CDE182574F04BDEA438EA15E7693CA93FE53971E275B3E7E1E7',
    'V8.0': '865A32602807C4C02992D35C7AC44825655223FDE8BCF44315BAB7BCD80EA7B6',
}
master_tails={}
for version,path in master_files.items():
    assert hashlib.sha256(path.read_bytes()).hexdigest().upper()==master_hashes[version],f'{version} master changed'
    master=path.read_text(encoding='utf-8')
    master_tails[version]=master[master.index(marker):]
assert hashlib.sha256((ROOT/data['source']).read_bytes()).hexdigest()==data['sha256'],'Catalogue changed'
rows=[]
for r in data['entries']:
    if r['status']!='verified': continue
    final=ROOT/r['final_image']; content=final.read_bytes()
    assert content[:8]==b'\x89PNG\r\n\x1a\n',f'Not PNG: {final}'
    width,height,depth,ctype,compression,filtering,interlace=struct.unpack('>IIBBBBB',content[16:29])
    assert width==height,f'Not square: {final}'
    idat=[]; pos=8; saw_end=False
    while pos<len(content):
        length=struct.unpack('>I',content[pos:pos+4])[0]
        kind=content[pos+4:pos+8]; payload=content[pos+8:pos+8+length]
        crc=struct.unpack('>I',content[pos+8+length:pos+12+length])[0]
        assert zlib.crc32(kind+payload)&0xffffffff==crc,f'PNG CRC error: {final}'
        if kind==b'IDAT': idat.append(payload)
        if kind==b'IEND': saw_end=True
        pos+=length+12
    pixels=zlib.decompress(b''.join(idat))
    assert saw_end and pixels,f'Invalid PNG payload: {final}'
    checksum=hashlib.sha256(content).hexdigest()
    attempt=next((a for a in r.get('attempts',[]) if a['path']==r['final_image']),None)
    if attempt: assert checksum==attempt['sha256'],f'Checksum mismatch: {final}'
    folder=ROOT/r['folder']
    archive_rel=(attempt or {}).get('full_master') or str((folder/'prompts'/f'{r["id"]}.full-master.txt').relative_to(ROOT))
    archive_path=ROOT/archive_rel
    archive=archive_path.read_text(encoding='utf-8')
    version=attempt.get('master_version',r.get('master_version','V7.1')) if attempt else r.get('master_version','V7.1')
    assert archive[archive.index(marker):]==master_tails[version],f'Permanent sections differ: {r["id"]} ({version})'
    prompt_rel=(attempt or {}).get('prompt') or str((folder/'prompts'/f'{r["id"]}.txt').relative_to(ROOT))
    prompt_path=ROOT/prompt_rel
    prompt=prompt_path.read_text(encoding='utf-8')
    assert len(prompt)<=32000 and len(re.findall(r'(?m)^## \d+\. ',prompt))==19,f'Invalid submission: {r["id"]}'
    report=ROOT/r['report']; links=0
    for target in re.findall(r'\]\(([^)]+)\)',report.read_text(encoding='utf-8')):
        if target.startswith(('http://','https://','#')): continue
        assert (report.parent/target).exists(),f'Broken report link: {report} -> {target}'
        links+=1
    rows.append(dict(id=r['id'],master_version=version,final_image=r['final_image'],width=width,height=height,png=True,png_crc_and_compressed_pixels_valid=True,sha256=checksum,permanent_sections_content_unchanged=True,comparison_normalizes_line_endings=True,submission_sections=19,review_links_checked=links,passed=True))
audit_time=datetime.now(timezone(timedelta(hours=5,minutes=30)))
audit=dict(date=audit_time.strftime('%d %B %Y')+' (Asia/Calcutta)',generated_at=audit_time.isoformat(timespec='seconds'),scope='Verified entries only; interim filesystem audit, not collection completion. Permanent text compared after universal newline normalization. Archive files are not rewritten.',verified_entries_checked=len(rows),entries=rows)
(ROOT/'VERIFICATION_AUDIT.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding='utf-8')
print(f'Interim audit passed for {len(rows)} verified entries; sources unchanged.')
print(dict(collections.Counter(r['status'] for r in data['entries'])))
