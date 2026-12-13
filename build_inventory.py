"""Build a source-linked image inventory; no image/API calls."""
import re, json, hashlib, unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent
existing=ROOT/'deity_inventory.json'
if existing.exists():
    previous=json.loads(existing.read_text(encoding='utf-8'))
    if any(r.get('attempts') or (r.get('status') not in ['queued','verified']) for r in previous.get('entries',[])):
        raise SystemExit('Inventory has live progress. Update it deliberately; rebuilding would reset state.')
SOURCE = ROOT / 'Comprehensive_List_Of_Hindu_Gods_And_Deities.md'
lines = SOURCE.read_text(encoding='utf-8').splitlines()
records = []
headings = {}
anchor = ''

def clean(value):
    return re.sub(r'\s+', ' ', value.replace('**', '').replace('*', '')).strip(' .:')

def add(name, line, kind='named entry', description='', key=None):
    name = clean(name)
    if not name: return
    records.append(dict(name=name, source_line=line, headings=list(headings.values()), anchor=anchor,
                        kind=kind, description=description or lines[line-1], key=key))

for number, line in enumerate(lines, 1):
    am = re.match(r'<a id="([^"]+)"', line)
    if am: anchor = am[1]
    hm = re.match(r'^(#{2,4}) (.+)', line)
    if hm:
        depth = len(hm[1]); title = hm[2]
        for d in list(headings):
            if d >= depth: del headings[d]
        headings[depth] = title
        if depth == 2 and re.match(r'(?:1[2-6])\.', title): break
        if title in ['2.1 Lord Shiva','2.2 Lord Vishnu','2.3 Lord Brahma','3.1 Devi Durga & The Navadurga','3.5 Devi Lakshmi & The Ashta Lakshmis','3.6 Devi Saraswati','4.1 Lord Ganesha','4.2 Lord Kartikeya (Murugan / Skanda)','4.3 Lord Ayyappa (Dharma Sastha)','8.1 Lord Hanuman']:
            nm = {'2.1 Lord Shiva':'Shiva','2.2 Lord Vishnu':'Vishnu','2.3 Lord Brahma':'Brahma','3.1 Devi Durga & The Navadurga':'Durga','3.5 Devi Lakshmi & The Ashta Lakshmis':'Lakshmi','3.6 Devi Saraswati':'Saraswati','4.1 Lord Ganesha':'Ganesha','4.2 Lord Kartikeya (Murugan / Skanda)':'Kartikeya','4.3 Lord Ayyappa (Dharma Sastha)':'Ayyappa','8.1 Lord Hanuman':'Hanuman'}[title]
            add(nm, number, 'principal deity')
        elif depth == 4 and title in ['Rama','Sita','Krishna','Radha','Balarama','Kali']:
            add(title, number, 'principal deity')
        elif title == 'Parvati and Sati':
            add('Parvati', number, 'principal deity'); add('Sati', number, 'goddess')
        continue
    if not headings or not re.match(r'\d+\.', list(headings.values())[0]): continue
    ctx = ' / '.join(headings.values())
    if line.startswith('|') and not re.match(r'^\|\s*:?-', line):
        cells = [clean(c) for c in line.strip('|').split('|')]
        if cells[0] in ['Term or form','Cosmic function in this framework','Form','Month in the cited account','Mother','Figure','Goddess or sacred seat','Goddess or temple identity','Deity or group','Category','Deity','#']: continue
        if list(headings.values())[-1] == '2. The Trimurti':
            for name in cells[1:3]: add(name,number,'overview reference')
        elif 'Celestial Beings, Ancestors, and Seers' in ctx:
            add(cells[0],number,'generic category',cells[1])
            if not cells[2].startswith('Musicians at'):
                for name in cells[2].split(','): add(name,number,'sacred being',cells[1])
        elif cells[0].isdigit():
            if cells[1]=='Vamana / Trivikrama':
                add('Vamana',number,'avatar, dwarf form'); add('Trivikrama',number,'avatar, cosmic-stride form')
            else: add(cells[1],number,'distinct form' if 'Murtis' in ctx else 'named manifestation')
        elif 'Twelve Adityas' in ctx: add(cells[1],number,'Aditya')
        elif cells[0]=='Jaya and Vijaya':
            add('Jaya',number,'divine guardian'); add('Vijaya',number,'divine guardian')
        elif cells[0]=='Prithvi and Dyaus':
            add('Prithvi',number,'Vedic deity'); add('Dyaus',number,'Vedic deity')
        elif cells[0]=='Shubha/Kshema and Labha':
            add('Shubha / Kshema',number,'devotional family figure'); add('Labha',number,'devotional family figure')
        elif cells[0]=='Mailara / Mallanna':
            add('Mailara',number,'regional deity'); add('Mallanna',number,'regional deity')
        elif cells[0]=='Sukhasana / Uma-Sahita':
            add('Sukhasana',number,'seated Shiva form'); add('Uma-Sahita',number,'Shiva with Uma')
        else: add(cells[0],number,'named entry')
    lm = re.match(r'^\s*\d+\.\s+(.+)', line)
    if lm:
        raw = lm[1]
        if raw.startswith('**'):
            name = raw[2:raw.find('**',2)]
        else: name = raw.split(':',1)[0].split(' (',1)[0]
        if 'Four Kumaras' in name or name.startswith('Sanaka,'):
            for nm in ['Sanaka','Sanandana','Sanatana','Sanatkumara']: add(nm,number,'sacred sage')
        elif 'Sanjna & Chhaya' in name:
            add('Sanjna',number,'goddess'); add('Chhaya',number,'goddess')
        elif name in ['East','South','West','North','Zenith']:
            pass
        else: add(name,number,'distinct form' if any(x in ctx for x in ['Forms','Murtis','Manifestations','Avatars','Narasimha','Bhairava','Rudra','Vinayaka']) else 'named entry')
    if line.startswith('- **Panchamukhi Hanuman:**'): add('Panchamukhi Hanuman',number,'distinct form')
    if 'major forms include Dakshina Kali' in line:
        for name in ['Dakshina Kali','Bhadrakali','Mahakali']: add(name,number,'distinct form')
    bm = re.match(r'^\s*- \*\*(.+?)\*\*', line)
    if bm:
        name = bm[1].strip(':')
        fields = ['Other Names','Consort','Consorts','Family','Vahana','Abode','Iconography','Name','Names','Identity','Narrative','Worship','Relationships','Variation','Type and tradition','Textual starting points','Textual starting point','Epithets','Attributes','Vahanas','Associated goddesses','Family traditions','Later devotional narrative','Parents','Animal association','Weapon','The Six Sacred Abodes (Arupadaiveedu)','The 8 Bhairavas','The 8 Principal Queens of Krishna in Dwarka','Radha Rani & The Ashta Sakhis (Eight Intimate Companions of Vrindavan)','Consorts in prominent Tamil traditions','Panchamukhi Hanuman','Source distinction','Narrative and relationships','Relationships and worship']
        if name in fields: continue
        if re.match(r'^(East|South|West|North|Zenith|Nadir)', name):
            vals=re.findall(r'\*\*(.+?)\*\*',line)
            if len(vals)>1: add(vals[1],number,'directional guardian')
        elif name=='Salasar Balaji & Mehandipur Balaji':
            add('Salasar Balaji',number,'temple manifestation'); add('Mehandipur Balaji',number,'temple manifestation')
        else: add(name,number,'named entry')
    # Explicit enumerated members embedded in prose, not captured by the table/list parser.
    if line.startswith('  - The 8 Sakhis:'):
        for name in re.findall(r'\*\*(.+?)\*\*',line): add(name,number,'sacred companion')
    if line.startswith('**Vasudeva, Sankarshana, Pradyumna, and Aniruddha**'):
        for name in ['Vasudeva','Sankarshana','Pradyumna','Aniruddha']: add(name+' (Chatur-Vyuha)',number,'emanation')
    if line.startswith('A familiar seven-mother group'):
        for name in ['Brahmani','Maheshvari','Kaumari','Vaishnavi','Varahi','Indrani','Chamunda','Narasimhi']: add(name,number,'Matrika')
    if line.startswith('**Pratyangira**'): add('Pratyangira',number,'goddess')
    if line.startswith('The Mudgala Purana organizes'):
        for name in ['Vakratunda','Ekadanta','Mahodara','Gajanana','Lambodara','Vikata','Vighnaraja','Dhumravarna']: add(name+' (Mudgala)',number,'distinct manifestation')
    if line.startswith('**Bhagavata enumeration, 3.12.12:**'):
        for name in ['Manyu','Manu','Mahinasa','Mahan','Shiva','Rtadhvaja','Ugraretas','Bhava','Kala','Vamadeva','Dhritavrata']: add(name+' (Bhagavata Rudra)',number,'source-specific Rudra')
    if line.startswith('**Brihadaranyaka 3.9.3:**'):
        for name in ['Agni','Prithvi','Vayu','Antariksha','Aditya','Dyaus','Chandra','Nakshatras']: add(name,number,'Upanishadic Vasu designation')
    if line.startswith('A familiar **later named enumeration**'):
        for name in ['Dhara','Dhruva','Soma','Apa','Anila','Anala','Pratyusha','Prabhasa']: add(name+' (later Vasu)',number,'source-specific Vasu')
    if line.startswith('The Ashvins are divine twins'):
        for name in ['Nasatya','Dasra']: add(name,number,'Ashvin twin')
    if line.startswith('**Panjurli, Bobbarya,'):
        for name in ['Panjurli','Bobbarya','Kalkuda','Kallurti / Kalburti','Pilichamundi','Koti','Chennaya']: add(name,number,'coastal daiva')

# Catalogue-name normalization and context-sensitive distinctions.
aliases = {
 'lord shiva':'shiva','shiva / parashiva':'shiva','lord vishnu':'vishnu',
 'lord hanuman':'hanuman','veda vyasa':'vyasa','sage markandeya':'markandeya',
 'king mahabali':'bali','bali':'bali','ashwatthama':'ashvatthama',
 'srimati radharani':'radha','radharani':'radha','manasa devi':'manasa',
 'mata ganga':'ganga','mata yamuna':'yamuna','mata saraswati':'saraswati river',
 'mata narmada':'narmada','mata godavari':'godavari','mata kaveri':'kaveri','mata sindhu':'sindhu','mata tapi':'tapi',
 'annapurna devi':'annapurna','kollur mookambika':'mookambika',
 'kaal bhairava':'kala bhairava','tripura sundari':'tripurasundari',
 'lalita':'tripurasundari','bhuvaneshwari':'bhuvaneshvari','veera':'veera lakshmi',
 'nandi':'nandi','adishesha':'adishesha','ananta shesha':'adishesha',
 'lord sudarshana':'sudarshana','devi rati':'rati','vishvakarma':'vishvakarma',
 'kartikeya':'kartikeya','dhatr':'dhata', 'dhatr / dhata':'dhata',
 'kamakshi':'kamakshi','vishalakshi':'vishalakshi','annapurna':'annapurna',
}
generic = {'Brahman / Parabrahman','Paramatman','Bhagavan / Ishvara','Antariksha','Aditya','Nakshatras',"Shiva's ganas",'Maruts','Vishvedevas','Devas','Asuras','Gandharvas','Apsaras','Yakshas & Yakshinis','Kinnaras & Kimpurushas','Nagas & Naginis','Vidyadharas','Pitris','Saptarishis'}

def slug(name):
    txt=unicodedata.normalize('NFKD',name).encode('ascii','ignore').decode()
    txt=re.sub(r'[^A-Za-z0-9.-]+','-',txt).strip('-.')
    if len(txt)>62: txt=txt[:53].rstrip('-')+'-'+hashlib.sha1(txt.encode()).hexdigest()[:6]
    return txt or 'Entry'

def folder_heading(title):
    m=re.match(r'(\d+)(?:\.(\d+))?\.?\s+(.+)',title)
    if m: return f'{int(m[1]):02d}'+(f'.{int(m[2]):02d}' if m[2] else '')+'-'+slug(m[3])
    return slug(title.replace('&','And'))

canonical={}; unique=[]
for rec in records:
    raw=rec['name']; base=re.sub(r'\s*\([^)]*\)','',raw).strip()
    base=re.sub(r'^Lord\s+|^Devi\s+','',base)
    primary=base.split(' / ')[0]
    key=aliases.get(base.lower(), aliases.get(primary.lower(),primary.lower()))
    ctx=' / '.join(rec['headings'])
    if rec['kind']=='overview reference':
        rec.update(status='covered-by',reason='Trimurti overview repeats the independently profiled deity/goddess.',target=key)
        continue
    # Separate explicitly source-specific iconographic systems and named local identities.
    if '24 Keshava' in ctx: key+='|24-murti'
    if 'Manvantara Avatars' in ctx and primary in ['Rishabha','Vishvaksena','Hari']: key+='|manvantara'
    if '(Chatur-Vyuha)' in raw: key+='|vyuha'
    if '(Mudgala)' in raw: key+='|mudgala'
    if '(Bhagavata Rudra)' in raw: key+='|bhagavata-rudra'
    if '(later Vasu)' in raw: key+='|later-vasu'
    if 'Ashta Sakhis' in ctx and primary=='Lalita': key='lalita|sakhi'
    if 'Shakti Peethas' in ctx and primary in ['Mahalakshmi','Tripurasundari','Sharada','Chhinnamasta']: key+='|temple-'+primary.lower()
    if 'Mata Saraswati' in raw: key='saraswati|river'
    rec['canonical_key']=key
    if raw in generic or rec['kind']=='generic category':
        rec.update(status='excluded', reason='Abstract term, unnamed collective, or generic classification; no independently specified character depiction.')
        continue
    if primary=='Narayana' and 'Supreme Metaphysical' in ctx:
        # The row names Vishnu and Krishna separately, so expand it below through later profiles.
        rec.update(status='covered-by',reason='Theological overview; Vishnu and Krishna have separate principal profiles.',target='vishnu; krishna')
        continue
    if primary=='Pradosha-associated Shiva':
        rec.update(status='covered-by',reason='Worship context without distinct iconography, covered by approved meditating Shiva.',target='0001-shiva'); continue
    if primary=='Sukhasana':
        rec.update(status='covered-by',reason='Generic seated Shiva is already represented by the approved seated ascetic sample; Uma-Sahita retained separately.',target='0001-shiva'); continue
    if primary=='Pashupatastra':
        rec.update(status='excluded',reason='Source identifies an epic weapon and explicitly does not assume an independent anthropomorphic deity. Weapon may occur in Kirata narrative.'); continue
    if key in canonical:
        rec.update(status='alias-of',target=canonical[key]['id'],reason='Repeated name/alias in the same depiction context; canonical entry retained.'); continue
    num = 1 if key=='shiva' else 2+sum(x['canonical_key']!='shiva' for x in unique)
    ident=f'{num:04d}-{slug(primary).lower()}'
    rec['id']=ident
    rec['status']='verified' if key=='shiva' else 'queued'
    rec['reason']='Approved sample, resolution limitation recorded.' if key=='shiva' else 'Eligible named candidate; verify exact form before generation.'
    pathparts=[folder_heading(t) for t in rec['headings']]
    # For a deity profile heading, do not repeat its standalone fourth-level heading.
    if len(pathparts)>1 and pathparts[-1].lower()==slug(primary).lower(): pathparts.pop()
    rec['folder']='output/'+'/'.join(pathparts+[slug(primary)])
    if key=='shiva': rec['folder']='output/02-The-Trimurti/02.01-Lord-Shiva/Shiva'
    if key=='shiva': rec['final_image']=rec['folder']+'/images/0001-shiva-v2.png'; rec['report']=rec['folder']+'/reports/0001-shiva.md'
    canonical[key]=rec; unique.append(rec)

data={'source':SOURCE.name,'sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),'inventory_version':1,'entries':unique,'occurrences':records,
 'coverage_policy':'All explicit named profile/list/table candidates and named embedded enumerations in sections 1–11. Sections 12–16 are reference/index/editorial material, not additional jobs. Incidental narrative people are participants, not automatically independent image jobs. Exact form research and a final manual coverage audit remain mandatory.'}
(ROOT/'deity_inventory.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
print(f'{len(unique)} canonical image candidates; {len(records)} source occurrences')
print(json.dumps([{'id':r['id'],'name':r['name'],'source_line':r['source_line'],'folder':r['folder']} for r in unique[:18]],ensure_ascii=False,indent=2))
