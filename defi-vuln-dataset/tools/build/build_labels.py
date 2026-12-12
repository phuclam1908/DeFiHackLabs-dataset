import csv, json, os, re
from collections import defaultdict
REPO='/home/plam/Downloads/defi-dataset/DeFiHackLabs-dataset'; os.chdir(REPO)
OUT='dataset'; LD=os.path.join(OUT,'labels'); os.makedirs(LD,exist_ok=True)
rows=json.load(open('/tmp/claude-1000/s/905473716847/scratchpad/build/rows2.json'))
BY={r['sample_id']:r for r in rows}
def sidp(p):
    m=re.search(r'/([a-z]+)/(0x[0-9a-fA-F]+)/',p)
    return '%s_%s.sol'%(m.group(1),m.group(2).lower()) if m else None
def newpath(sid):
    r=BY[sid]; return '%s/labeled/%s'%(r['out_dir'],os.path.basename(r['source_path']))

# --- statement labels
stmt=defaultdict(list)
for e in json.load(open('dataset_v2/views/statement_proposed.smartbugs.json')):
    s=sidp(e['path'])
    if s in BY:
        for v in e['vulnerabilities']: stmt[s].append(dict(lines=v['lines'],category=v['category']))
base33=defaultdict(list)
for e in json.load(open('dataset_bundles_2026-12-05/01_verified/final.json')):
    s=sidp(e['path'])
    if s in BY:
        for v in e['vulnerabilities']: base33[s].append(dict(lines=v['lines'],category=v['category']))
# --- function labels
fn={}
for c in json.load(open('report/manual_gt_round2_2026-12-09/ready_function_gt.json'))['contracts']:
    s=sidp(c['source']['path'])
    if s in BY: fn[s]=c['locations']
# --- unverified / review candidates
def load_gt(p):
    try: d=json.load(open(p))
    except Exception: return {}
    out=defaultdict(list)
    for e in (d if isinstance(d,list) else d.get('entries',[])):
        s=sidp(e.get('path',''))
        if s in BY:
            for v in e.get('vulnerabilities',[]): out[s].append(dict(lines=v['lines'],category=v['category']))
    return out
unver=load_gt('dataset_bundles_2026-12-05/02_ai_labels_need_verification/ground_truth_ai_candidates.json')
revcd=load_gt('dataset_bundles_2026-12-05/03_missing_evidence_manual_review/ground_truth_review_candidates.json')
# --- blockers
blk={}
for r in csv.DictReader(open('report/manual_gt_round2_2026-12-09/cases_265.csv')):
    blk[r['sample_id']]=dict(reason=r['reason'],blocker=r.get('primary_blocker','') or r.get('blocker',''),
                             claim_status=r['source_claim_status'])

def entry(sid, lines=None, locs=None, extra=None):
    r=BY[sid]
    e=dict(sample_id=sid, path=newpath(sid), project=r['project'], chain=r['chain'],
           address=r['address'], incident_date='%s-%s-%s'%(r['date'][:4],r['date'][4:6],r['date'][6:8]),
           category=r['category'] or None, logic_scope=r['logic_scope'],
           source_sha256=r['sha256'], compiler=r['compiler'] or None)
    if lines is not None: e['vulnerabilities']=lines
    if locs is not None:  e['function_locations']=locs
    if extra: e.update(extra)
    return e

NOTE_PROPOSED=('Nhan o trang thai DE XUAT. Chua co review doc lap (independent_review_completed=0), '
               'chua replay exploit. Vi tri khong duoc gan nhan la CHUA XAC DINH, khong phai khong co loi.')
def dump(name, tier, desc, entries, verified, extra=None):
    d=dict(schema_version=1, tier=tier, description=desc,
           verification=dict(independent_review_completed=0, formal_confirmed=0,
                             exploit_replayed=0, reviewers=1, static_source_review=verified),
           taxonomy=dict(profile='round2-internal-18', dasp_compatible=False),
           count=len(entries), note=NOTE_PROPOSED)
    if extra: d.update(extra)
    d['entries']=entries
    json.dump(d, open(os.path.join(LD,name),'w'), ensure_ascii=False, indent=1)
    print('  %-42s %3d' % (name, len(entries)))

ready=[s for s in BY if BY[s]['ready']=='True']
notready=[s for s in BY if BY[s]['ready']!='True']

print('labels/:')
dump('00_confirmed_formal.json','0_confirmed',
     'Nhan da dat DU 7 approval_checks cua dataset_v2/policy.json, co receipt va reviewer doc lap. Hien RONG.',
     [], False, dict(empty_by_design=True,
        requires=['source_verified','historical_target_binding_verified','location_verified',
                  'root_cause_supported','preconditions_verified','category_verified',
                  'independent_review_completed']))
dump('01_verified_static.json','1_static_verified',
     'Nhan da doi chieu truc tiep voi source boi 1 reviewer, qua 6 dieu kien profile manual-static-evidence-v1-round2.',
     [entry(s, lines=stmt.get(s) or base33.get(s) or None, locs=fn.get(s),
            extra=dict(in_locked_baseline=BY[s]['in_locked_baseline'])) for s in sorted(ready)], True)
dump('02_locked_baseline.json','locked_baseline',
     'Bo 33 mau nguoi dung tu ra tay, khoa hash tu 2026-12-05, khong bi ghi de. Giao 28 mau voi 01_verified_static.',
     [entry(s, lines=base33.get(s), extra=dict(static_package_ready=BY[s]['ready']=='True')) for s in sorted(base33)], True,
     dict(baseline_sha256='6973bf2975172ebd4a2b287cb47c42ba37a42fe90dae8d1fc8d79307972a25ac'))
dump('03_unverified.json','4_label_unverified',
     'Nhan sinh tu doi chieu tu dong, CHUA duoc kiem dinh tren source. Khong dung lam ground truth.',
     [entry(s, lines=unver.get(s)) for s in sorted(unver)], False)
dump('04_insufficient_evidence.json','5_insufficient_evidence',
     'Chua du bang chung theo vong hai. Ly do va viec con thieu ghi trong truong blocker.',
     [entry(s, lines=revcd.get(s), extra=dict(blocker=blk.get(s,{}))) for s in sorted(notready)], False)
