"""Local artifact bookkeeping only. Images are generated with the built-in tool."""
import argparse, collections, hashlib, json, re, shutil, struct
from pathlib import Path
ROOT=Path(__file__).resolve().parent
DB=ROOT/'deity_inventory.json'
ACTIVE_MASTER_VERSION='V8.0'
ACTIVE_MASTER=ROOT/'Divine_Fantasy_Anime_Master_Prompt_V8.0.txt'
ACTIVE_TEMPLATE=ROOT/'v8.0-tool-template.txt'

def read(): return json.loads(DB.read_text(encoding='utf-8'))
def save(data): DB.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
def entry(data,ident): return next(r for r in data['entries'] if r['id']==ident)
def local(relative):
    path=(ROOT/relative).resolve()
    if not path.is_relative_to(ROOT): raise ValueError('Path outside workspace')
    return path
def section(text,n):
    m=re.search(rf'(?m)^## {n}\. ',text)
    end=re.search(r'(?m)^## \d+\. ',text[m.end():])
    return text[m.start():m.end()+end.start() if end else len(text)].strip()

def tracker(data):
    path=ROOT/'GENERATION_CHECKLIST.md'
    old=path.read_text(encoding='utf-8')
    marker='\n## Complete catalogue inventory\n'
    if marker in old: old=old.split(marker)[0]
    old=old.replace('Full catalogue coverage inventory: **PENDING**; build before the post-approval batch. The single sample row below is not the complete deity inventory.',f'Full catalogue coverage inventory: **BUILT** — {len(data["entries"])} canonical candidates; see the inventory below and `deity_inventory.json`. Final manual reconciliation remains pending.')
    old=re.sub(r'Full catalogue coverage inventory: \*\*BUILT\*\* — \d+ canonical candidates;',f'Full catalogue coverage inventory: **BUILT** — {len(data["entries"])} canonical candidates;',old)
    stats=collections.Counter(r['status'] for r in data['entries'])
    out=[old.rstrip(),marker.strip(),'','Source-linked working inventory. A queued candidate still needs exact form research; no queued or unresolved entry counts as completed.','',f'Current canonical totals: {dict(stats)}.','',data['coverage_policy'],'','| ID | Name / context | Source line | Status | Folder / final | Prompt | Review |','| --- | --- | --- | --- | --- | --- | --- |']
    for r in data['entries']:
        target=r.get('final_image',r['folder'])
        label='Final image' if 'final_image' in r else 'Entry folder (created when processing)'
        status=r['status']+(': '+r['target'] if r.get('target') else '')
        prompt_link=f'[Prompt]({r["prompt"]})' if r.get('prompt') else '—'
        report_link=f'[Review]({r["report"]})' if r.get('report') else '—'
        out.append(f'| {r["id"]} | {r["name"].replace("|","/")} | {r["source_line"]} | {status} | [{label}]({target}) | {prompt_link} | {report_link} |')
    out+=['','## Source occurrence dispositions','','Repeated names point to canonical IDs; exclusions retain reasons.','', '| Line | Name | Disposition | Reason |','| --- | --- | --- | --- |']
    current={r['id']:r for r in data['entries']}
    for r in data['occurrences']:
        actual=current.get(r.get('id'),r)
        status=actual['status']
        disposition=actual.get('target',actual.get('id',''))
        out.append(f'| {r["source_line"]} | {r["name"].replace("|","/")} | {status}: {disposition} | {actual.get("reason","").replace("|","/")} |')
    out+=['','## Scope audit notes','','- Sections 1–11 provide substantive candidates; sections 12–16 are a repeated quick-reference matrix, glossary, navigation, bibliography and editorial limits. Their references do not create duplicate image jobs.','- Unnamed Yogini ensembles, the five cosmic acts/five face names as parts of Sadashiva, unnamed deity collectives, and household worship-role categories do not provide additional independently specified characters.','- Jyotirlinga and other named shrine manifestations remain candidates; research must preserve their actual sacred form rather than invent a human body for a lingam or flame.','- Name pairs representing separate people/forms are split where explicitly distinguished; aliases within one entry remain mapped together.','- Incidental narrative participants are included in their scene as required; mention alone does not make every narrative human an independently commissioned deity portrait.','- Final manual coverage reconciliation is required before claiming the complete collection finished.','']
    path.write_text('\n'.join(out),encoding='utf-8')

def render_prompts(plan):
    if not isinstance(plan.get('feet_visibility'),str) or not plan['feet_visibility'].strip():
        raise ValueError('V8.0 plan must state feet_visibility; use N/A with a specific reason for nonhumanoid or aniconic forms')
    master=ACTIVE_MASTER.read_text(encoding='utf-8')
    section1=section(master,1).replace('[DEITY / CHARACTERS]',plan['subject'])
    for label,key in [('Traditional form or regional tradition','form'),('Scene, action, or emotion','scene'),('Environment','environment'),('Pose','pose'),('Specific companions or vahana','companions'),('Palette and lighting','lighting')]:
        section1=section1.replace(f'{label}: AUTO',f'{label}: {plan[key]}')
    section1=section1.replace('MANDATORY REQUIREMENTS\n',f'FOOT AND LEG VISIBILITY PLAN: {plan["feet_visibility"]}\n\nMANDATORY REQUIREMENTS\n')
    section1=section1.replace('Primary style reference: attached image explicitly designated by the user, when available',f'Primary style reference: Written {ACTIVE_MASTER_VERSION} direction; maintain the approved sample collection quality with visibly DRAWN 2D ANIME contours and soft painterly shading, not CGI.')
    section1=section1.replace('OUTPUT\n', 'COMPOSITION PRIORITY: Establish a pulled-back full-figure camera BEFORE drawing. The complete figure, highest crown/jata/weapon/aureole and lowest garment/foot/support must fit INSIDE the scene with clear air above and ground below. Reserve roughly 10–12 percent top breathing room for essential features. Never enlarge the figure until its hair, crown or sacred objects touch the canvas. This is an environmental full-body composition, not a close portrait. Use painted anime background depth, not photographic depth-of-field blur.\n\nOUTPUT\n')
    full=master.replace(section(master,1),section1)
    sample=ACTIVE_TEMPLATE.read_text(encoding='utf-8')
    sections={n:section(sample,n) for n in range(2,20)}
    sections[3]=sections[3].replace("suited to Shiva's serenity, power and ascetic restraint",'suited to the selected deity and form')
    sections[5]=sections[5].replace('Exactly two underlying legs for this form.','Use exactly the underlying leg count appropriate to the selected form, usually two.')
    sections[8]=sections[8].replace("For Shiva, use selected trishula, damaru, rudraksha, crescent, serpent and other prescribed features. Assign each held object to an intended hand; here both hands meditate and trident is planted with drum tied to it.",'Assign the form-specific objects, mudras and support relationships exactly as specified in Section 1.')
    sections[9]=sections[9].replace('Shiva with Nandi is appropriate.','Use only the animal association specified by the selected traditional form.')
    sections[12]=sections[12].replace('here Kailash-inspired Himalayan ledge and alpine pool','as specified in Section 1')
    sections[13]=sections[13].replace('here sapphire/teal/ash-white with restrained warm dawn, cool shadows and reflected light','as specified in Section 1, with colored shadows and reflected light')
    sections[14]=sections[14].replace("Preserve Shiva's ascetic simplicity, not royal costume excess.",'Preserve the selected form\'s traditional level of simplicity or ornamentation.')
    sections[17]=sections[17].replace('this selected Shiva has two arms','use the exact counts selected in Section 1')
    submission=f'DIVINE FANTASY ANIME {ACTIVE_MASTER_VERSION} — faithful tool-length adaptation covering all 19 sections.\n\n'+section1+'\n\n'+'\n\n'.join(sections.values())
    if len(submission)>32000: raise ValueError(f'Prompt too long: {len(submission)}')
    return full,submission

def prepare(data,ident,planfile):
    r=entry(data,ident)
    if r['status']=='verified': raise ValueError('Already verified')
    plan=json.loads(local(planfile).read_text(encoding='utf-8'))
    folder=local(r['folder'])
    for kind in ['images','prompts','reports']: (folder/kind).mkdir(parents=True,exist_ok=True)
    full,submission=render_prompts(plan)
    files={'full-master.txt':full,'txt':submission,'plan.json':json.dumps(plan,ensure_ascii=False,indent=2)}
    for suffix,content in files.items():
        p=folder/'prompts'/f'{ident}.{suffix}'
        if p.exists() and p.read_text(encoding='utf-8')!=content: raise ValueError(f'Would overwrite different prompt: {p}')
        p.write_text(content,encoding='utf-8')
    r.update(status='in-progress',master_version=ACTIVE_MASTER_VERSION,plan=plan,prompt=str((folder/'prompts'/f'{ident}.txt').relative_to(ROOT)).replace('\\','/'))
    save(data); tracker(data)
    print(json.dumps({'id':ident,'folder':r['folder'],'prompt':r['prompt'],'characters':len(submission)},ensure_ascii=False))

def prepare_revision(data,ident,planfile,version):
    r=entry(data,ident)
    if r['status']=='verified': raise ValueError('Already verified')
    attempts=r.get('attempts',[])
    if len(attempts)>=3 or version!=len(attempts)+1:
        raise ValueError('Revision must be the next version and within the three-attempt limit')
    plan=json.loads(local(planfile).read_text(encoding='utf-8'))
    full,submission=render_prompts(plan)
    folder=local(r['folder'])
    for kind in ['images','prompts','reports']: (folder/kind).mkdir(parents=True,exist_ok=True)
    stem=f'{ident}-v{version}'
    files={f'{stem}.full-master.txt':full,f'{stem}.txt':submission,f'{stem}.plan.json':json.dumps(plan,ensure_ascii=False,indent=2)}
    for name,content in files.items():
        path=folder/'prompts'/name
        if path.exists() and path.read_text(encoding='utf-8')!=content:
            raise ValueError(f'Would overwrite different revision prompt: {path}')
        path.write_text(content,encoding='utf-8')
    rel=lambda name: str((folder/'prompts'/name).relative_to(ROOT)).replace('\\','/')
    r['pending_revision']={'version':version,'master_version':ACTIVE_MASTER_VERSION,'prompt':rel(f'{stem}.txt'),'full_master':rel(f'{stem}.full-master.txt'),'plan':rel(f'{stem}.plan.json')}
    r['status']='in-progress'
    save(data); tracker(data)
    print(json.dumps({'id':ident,'version':version,'prompt':r['pending_revision']['prompt'],'characters':len(submission)},ensure_ascii=False))

def register(data,ident,source,version):
    r=entry(data,ident); folder=local(r['folder'])
    dest=folder/'images'/f'{ident}-v{version}.png'
    if dest.exists(): raise ValueError('Image version already exists')
    content=Path(source).read_bytes()
    if content[:8]!=b'\x89PNG\r\n\x1a\n': raise ValueError('Output is not PNG')
    width,height=struct.unpack('>II',content[16:24])
    dest.write_bytes(content)
    attempt={'version':version,'path':str(dest.relative_to(ROOT)).replace('\\','/'),'width':width,'height':height,'sha256':hashlib.sha256(content).hexdigest()}
    prepared=r.get('pending_revision')
    if prepared and prepared.get('version')==version:
        attempt.update({k:prepared[k] for k in ['master_version','prompt','full_master','plan']})
        r.pop('pending_revision')
    r.setdefault('attempts',[]).append(attempt); r['status']='generated'
    save(data); tracker(data); print(json.dumps(attempt))

def review(data,ident,reviewfile):
    r=entry(data,ident); assessment=json.loads(local(reviewfile).read_text(encoding='utf-8'))
    selected=next(a for a in r['attempts'] if a['version']==assessment['selected_version'])
    master_version=selected.get('master_version',r.get('master_version','V7.1'))
    r.update(status=assessment['status'],final_image=selected['path'],assessment=assessment,master_version=master_version,prompt=selected.get('prompt',r['prompt']))
    path=local(r['folder'])/'reports'/f'{ident}.md'
    prompt=selected.get('prompt',r['prompt'])
    full_master=selected.get('full_master',str((local(r['folder'])/'prompts'/f'{ident}.full-master.txt').relative_to(ROOT)).replace('\\','/'))
    plan=selected.get('plan',str((local(r['folder'])/'prompts'/f'{ident}.plan.json').relative_to(ROOT)).replace('\\','/'))
    prompt_label='Exact selected prompt' if selected.get('prompt') or selected['version']==1 else 'Base generation prompt (see exact edit prompt below)'
    out=[f'# {ident} — {r["name"]}','','Method: built-in image generation/editing.','',f'Status: **{r["status"]}**.',f'Master version: **{master_version}**.',f'Source: `{data["source"]}` line {r["source_line"]}; '+ ' / '.join(r['headings']), '',f'Actual selected file: **{selected["width"]} × {selected["height"]}, PNG**. Requested 2000 × 2000 where supported; no upscaling.','',f'[Final image](../images/{Path(selected["path"]).name})',f'[{prompt_label}](../prompts/{Path(prompt).name})',f'[Full {master_version} archive](../prompts/{Path(full_master).name})',f'[Form plan and source links](../prompts/{Path(plan).name})','','## Visual observations','']
    if selected.get('prompt'):
        out+=['Historical original prompt/archive: '+f'[{ident}.txt](../prompts/{ident}.txt), '+f'[{ident}.full-master.txt](../prompts/{ident}.full-master.txt).','']
    out+=assessment['observations']
    edits=sorted((local(r['folder'])/'prompts').glob('*-edit.txt'))
    if edits:
        out+=['','Exact edit prompts: '+', '.join(f'[{p.name}](../prompts/{p.name})' for p in edits)]
    out+=['','## Verification checklist','']
    for check in assessment['checks']:
        if check.get('na'):
            out.append(f'- {check["label"]}: N/A ({check["evidence"]})')
        else:
            out.append(f'- [{"x" if check["pass"] else " "}] {check["label"]}: {check["evidence"]}')
    out+=['','## Attempts','']+[f'- v{a["version"]}: `{Path(a["path"]).name}`, {a["width"]} × {a["height"]}; SHA-256 `{a["sha256"]}`.' for a in r['attempts']]
    out+=['','Limits: concealed anatomy cannot be directly verified; fine overlapping digits are a visual judgment. A checked visual pass is not a claim of photogrammetric or canonical certainty.','']
    path.write_text('\n'.join(out),encoding='utf-8'); r['report']=str(path.relative_to(ROOT)).replace('\\','/')
    save(data); tracker(data); print(f'{ident}: {r["status"]}')

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('command',choices=['tracker','prepare','prepare-revision','register','review','next','cover']); p.add_argument('args',nargs='*'); a=p.parse_args(); d=read()
    if a.command=='tracker': tracker(d); print('Tracker refreshed')
    elif a.command=='prepare': prepare(d,*a.args)
    elif a.command=='prepare-revision': prepare_revision(d,a.args[0],a.args[1],int(a.args[2]))
    elif a.command=='register': register(d,a.args[0],a.args[1],int(a.args[2]))
    elif a.command=='review': review(d,*a.args)
    elif a.command=='next':
        pending=[r for r in d['entries'] if r['status'] in ['in-progress','generated']]
        queued=[r for r in d['entries'] if r['status']=='queued']
        unresolved=[r for r in d['entries'] if r['status'] in ['blocked','needs-review']]
        print(json.dumps({
            'pending':[{k:r.get(k) for k in ['id','status','prompt','final_image']} for r in pending],
            'next_queued':[{k:r.get(k) for k in ['id','name','source_line','description','folder']} for r in queued[:5]],
            'deferred_exceptions':[{k:r.get(k) for k in ['id','status','reason','report']} for r in unresolved]
        },ensure_ascii=False,indent=2))
    elif a.command=='cover':
        r=entry(d,a.args[0]); target=entry(d,a.args[1])
        if r.get('attempts'): raise ValueError('Generated candidate needs deliberate reconciliation, not automatic alias conversion')
        if target['status']!='verified': raise ValueError('Coverage target must be verified')
        r.update(status='covered-by',target=target['id'],reason=a.args[2],folder=target['folder'],prompt=target.get('prompt',''),final_image=target['final_image'],report=target['report'])
        save(d); tracker(d); print(r['id']+': covered-by '+target['id'])
