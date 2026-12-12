import csv, json, os, re, sys
REPO = '/home/plam/Downloads/defi-dataset/DeFiHackLabs-dataset'
os.chdir(REPO)

cases_csv = list(csv.DictReader(open('report/manual_gt_round2_2026-12-09/cases_265.csv')))
summary = list(csv.DictReader(open('summary.csv')))
sumk = {}
for r in summary:
    sumk[(r['chain'], r['address'].lower())] = r

d = json.load(open('dataset_v2/dataset.json'))
V2C = {c['contract_id']: c for c in d['contracts']}
CASES = {c['case_id']: c for c in d['cases']}
FIND = d['findings']

def sid_of(cid):
    m = re.match(r'([a-z]+):(0x[0-9a-fA-F]+):', cid)
    return '%s_%s.sol' % (m.group(1), m.group(2).lower())

# contract -> case
c2case = {}
for cs in CASES.values():
    for cid in cs['contract_ids']:
        c2case[sid_of(cid)] = cs
# contract -> findings
c2find = {}
for f in FIND:
    c2find.setdefault(sid_of(f['contract_id']), []).append(f)

rows = []
miss_date = []
for r in cases_csv:
    sid = r['sample_id']
    chain = r['chain']; addr = r['id_address'].lower()
    s = sumk.get((chain, addr))
    date = (s or {}).get('date', '')
    project = r['project'] or (s or {}).get('project', '')
    cs = c2case.get(sid)
    poc = (cs or {}).get('poc', {}).get('path', '') or (s or {}).get('poc_url', '')
    if not date:
        m = re.search(r'src/test/(\d{4})-(\d{2})/', poc or '')
        if m: date = m.group(1) + m.group(2) + '00'
        else: miss_date.append((sid, project, poc))
    rows.append(dict(
        sample_id=sid, project=project, chain=chain, address=addr,
        date=date, category=r['category'].strip(),
        logic_scope=r['logic_scope_retained'],
        ready=r['static_package_ready'], round1=r['round1_ready'],
        source_path=r['source_path'], sha256=r['source_sha256'],
        layout=r['source_file_layout'], nfiles=r['verified_source_files'],
        compile_ok='', poc_path=poc,
        poc_url=r['poc_url'] or (s or {}).get('poc_url',''),
        notion=(s or {}).get('notion_url',''),
        compiler=(s or {}).get('compiler',''),
        case_id=(cs or {}).get('case_id',''),
        case_scope=(cs or {}).get('scope',''),
        n_findings=len(c2find.get(sid, [])),
        in_summary=bool(s),
    ))
# compile from v2
for row in rows:
    for cid, c in V2C.items():
        if sid_of(cid) == row['sample_id']:
            row['compile_ok'] = str((c.get('saved_compile') or {}).get('passed'))
            break

print('tổng:', len(rows))
print('thiếu date:', len(miss_date))
for x in miss_date[:12]: print('   ', x)
print('không có trong summary.csv:', sum(1 for r in rows if not r['in_summary']))
print('date dạng ...00 (chỉ có tháng):', sum(1 for r in rows if r['date'].endswith('00')))
json.dump(rows, open('/tmp/claude-1000/s/905473716847/scratchpad/build/rows.json','w'), ensure_ascii=False, indent=1)
