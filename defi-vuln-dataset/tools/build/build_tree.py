import csv, json, os, re, glob, shutil, hashlib, sys
from collections import defaultdict, Counter

REPO = '/home/plam/Downloads/defi-dataset/DeFiHackLabs-dataset'
os.chdir(REPO)
OUT = 'dataset'
if os.path.exists(OUT):
    print('ĐÃ TỒN TẠI %s -> dừng' % OUT); sys.exit(1)

rows = json.load(open('/tmp/claude-1000/s/905473716847/scratchpad/build/rows.json'))

# ---- 1. vá 6 ngày thiếu theo tên dự án
summary = list(csv.DictReader(open('summary.csv')))
pdate = defaultdict(set)
for s in summary:
    if s['date']: pdate[s['project'].strip().lower()].add(s['date'])
for r in rows:
    if r['date'].endswith('00'):
        c = sorted(pdate.get(r['project'].strip().lower(), []))
        if c: r['date'] = c[0]; r['date_source'] = 'project_match'
        else: r['date_source'] = 'poc_month_only'
    else:
        r['date_source'] = 'summary'

# ---- 2. thư mục source gốc
rootdirs = {}
for d in glob.glob('*/*@0x*'):
    chain, addr = os.path.basename(d).split('@')
    rootdirs[(chain, addr.lower())] = d
for r in rows:
    r['root_dir'] = rootdirs.get((r['chain'], r['address']), '')

# ---- 3. tier xác minh
f33 = set()
for e in json.load(open('dataset_bundles_2026-12-05/01_verified/final.json')):
    m = re.search(r'/([a-z]+)/(0x[0-9a-fA-F]+)/', e['path'])
    f33.add('%s_%s.sol' % (m.group(1), m.group(2).lower()))
for r in rows:
    rd = r['ready'] == 'True'; bl = r['sample_id'] in f33
    r['in_locked_baseline'] = bl
    if rd and bl:   r['tier'] = '1_static_verified_and_locked'
    elif rd:        r['tier'] = '2_static_verified'
    elif bl:        r['tier'] = '3_locked_baseline_only'
    elif r['category']: r['tier'] = '4_label_unverified'
    else:           r['tier'] = '5_insufficient_evidence'

# ---- 4. phân hộc single / multi
MULTI = 'multi_contract_logic'
multi_rows = [r for r in rows if r['logic_scope'] == MULTI]
single_rows = [r for r in rows if r['logic_scope'] != MULTI]
bycase = defaultdict(list)
for r in multi_rows: bycase[r['case_id']].append(r)

V2 = json.load(open('dataset_v2/dataset.json'))
CASES = {c['case_id']: c for c in V2['cases']}

def datedir(ymd):
    return '%s-%s-%s' % (ymd[:4], ymd[4:6], ymd[6:8])

def copy_source(rootdir, dest):
    n = 0
    if not rootdir: return 0
    os.makedirs(dest, exist_ok=True)
    for f in sorted(os.listdir(rootdir)):
        p = os.path.join(rootdir, f)
        if os.path.isfile(p) and f.endswith('.sol'):
            shutil.copy2(p, os.path.join(dest, f)); n += 1
        elif os.path.isdir(p) and f == 'implementation':
            for g in sorted(os.listdir(p)):
                if g.endswith('.sol'):
                    os.makedirs(os.path.join(dest, 'implementation'), exist_ok=True)
                    shutil.copy2(os.path.join(p, g), os.path.join(dest, 'implementation', g)); n += 1
    return n

def sha(p): return hashlib.sha256(open(p,'rb').read()).hexdigest()

def base_meta(r):
    return dict(
        sample_id=r['sample_id'], project=r['project'], chain=r['chain'],
        address=r['address'], incident_date=datedir(r['date']), date_source=r['date_source'],
        category=r['category'] or None, category_profile='round2-internal-18' if r['category'] else None,
        logic_scope=r['logic_scope'], verification_tier=r['tier'],
        static_package_ready=r['ready'] == 'True', in_locked_baseline=r['in_locked_baseline'],
        saved_compile_passed=r['compile_ok'], compiler=r['compiler'] or None,
        labeled_file_sha256=r['sha256'],
        original_verified_source_files=int(r['nfiles'] or 0),
        poc_url=r['poc_url'] or None, notion_url=r['notion'] or None,
        case_id=r['case_id'] or None, case_scope=r['case_scope'] or None,
        formal_confirmed=False,
        note='Nhan o trang thai de xuat: chua review doc lap, chua replay exploit.',
    )

used = set(); placed = []
def uniq(bucket, cat, ymd):
    base = os.path.join(OUT, bucket, cat or '_unclassified', datedir(ymd))
    p = base; i = 2
    while p in used: p = '%s_%02d' % (base, i); i += 1
    used.add(p); return p

# ---- single
for r in sorted(single_rows, key=lambda x: (x['category'], x['date'], x['sample_id'])):
    dst = uniq('single_contract', r['category'], r['date'])
    os.makedirs(os.path.join(dst, 'labeled'), exist_ok=True)
    lab = os.path.join(dst, 'labeled', os.path.basename(r['source_path']))
    shutil.copy2(r['source_path'], lab)
    n = copy_source(r['root_dir'], os.path.join(dst, 'source'))
    m = base_meta(r); m['labeled_file'] = 'labeled/' + os.path.basename(r['source_path'])
    m['original_source_files_copied'] = n
    m['original_source_available'] = bool(r['root_dir'])
    json.dump(m, open(os.path.join(dst,'meta.json'),'w'), ensure_ascii=False, indent=1)
    r['out_dir'] = dst; placed.append(r)

# ---- multi (theo case)
for cid, group in sorted(bycase.items(), key=lambda kv: (min(x['date'] for x in kv[1]), kv[0])):
    cat = next((x['category'] for x in sorted(group, key=lambda z: z['sample_id']) if x['category']), '')
    ymd = min(x['date'] for x in group)
    dst = uniq('multi_contract', cat, ymd)
    cs = CASES.get(cid, {})
    tgt, rel = [], []
    for r in sorted(group, key=lambda z: z['sample_id']):
        role = 'target' if (r['category'] or r['n_findings'] > 0) else 'related'
        sub = os.path.join(dst, role, r['address'])
        os.makedirs(os.path.join(sub, 'labeled'), exist_ok=True)
        shutil.copy2(r['source_path'], os.path.join(sub,'labeled',os.path.basename(r['source_path'])))
        n = copy_source(r['root_dir'], os.path.join(sub, 'source'))
        m = base_meta(r); m['role'] = role
        m['labeled_file'] = 'labeled/' + os.path.basename(r['source_path'])
        m['original_source_files_copied'] = n
        m['original_source_available'] = bool(r['root_dir'])
        json.dump(m, open(os.path.join(sub,'meta.json'),'w'), ensure_ascii=False, indent=1)
        (tgt if role=='target' else rel).append(r['address'])
        r['out_dir'] = sub; placed.append(r)
    json.dump(dict(
        case_id=cid, project_names=cs.get('project_names'),
        incident_date=datedir(ymd), category=cat or None,
        scope=cs.get('scope'), grouping_basis=cs.get('grouping_basis'),
        poc=cs.get('poc'), notion_urls=cs.get('notion_urls'),
        contracts_in_dataset=len(group), targets=tgt, related=rel,
        component_package_complete=cs.get('component_package_complete'),
        missing_components=cs.get('component_requirements'),
        note=('Thu muc con duoc dat ten theo dia chi contract de khong tiet lo ten du an. '
              'Cac component con thieu ghi o missing_components: source chua co trong dataset.'),
    ), open(os.path.join(dst,'case.json'),'w'), ensure_ascii=False, indent=1)

print('đã đặt:', len(placed), '/ 265')
print('single:', sum(1 for r in placed if r['out_dir'].startswith(OUT+'/single')))
print('multi :', sum(1 for r in placed if r['out_dir'].startswith(OUT+'/multi')))
json.dump(rows, open('/tmp/claude-1000/s/905473716847/scratchpad/build/rows2.json','w'), ensure_ascii=False, indent=1)
