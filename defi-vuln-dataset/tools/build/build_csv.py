import csv, json, os, re
from collections import defaultdict, Counter
REPO='/home/plam/Downloads/defi-dataset/DeFiHackLabs-dataset'; os.chdir(REPO)
OUT='dataset'; CD=os.path.join(OUT,'csv'); os.makedirs(CD,exist_ok=True)
rows=json.load(open('/tmp/claude-1000/s/905473716847/scratchpad/build/rows2.json'))
BY={r['sample_id']:r for r in rows}
def dd(y): return '%s-%s-%s'%(y[:4],y[4:6],y[6:8])
def lp(r): return '%s/labeled/%s'%(r['out_dir'],os.path.basename(r['source_path']))

# ---- SmartBugs thuần cho bộ ready, nhãn cấp câu lệnh
sp={}
for e in json.load(open('dataset_v2/views/statement_proposed.smartbugs.json')):
    m=re.search(r'/([a-z]+)/(0x[0-9a-fA-F]+)/',e['path'])
    if m: sp['%s_%s.sol'%(m.group(1),m.group(2).lower())]=e
ent=[]
for s in sorted(BY):
    if BY[s]['ready']!='True' or s not in sp: continue
    e=sp[s]
    ent.append(dict(name=os.path.basename(lp(BY[s])), path=lp(BY[s]),
                    pragma=e.get('pragma'), source=e.get('source'),
                    vulnerabilities=e['vulnerabilities']))
json.dump(ent, open(os.path.join(OUT,'labels','05_eval_statement_smartbugs.json'),'w'), ensure_ascii=False, indent=1)
print('05_eval_statement_smartbugs.json  %3d contract / %3d vi tri'%(len(ent),sum(len(x['vulnerabilities']) for x in ent)))

# ---- index_all.csv
cols=['sample_id','project','incident_date','chain','address','bucket','category','logic_scope',
      'verification_tier','static_package_ready','in_locked_baseline','formal_confirmed',
      'saved_compile_passed','compiler','labeled_path','labeled_sha256',
      'original_source_files','original_source_available','case_id','case_scope',
      'date_source','poc_url','notion_url']
def rec(r):
    return dict(sample_id=r['sample_id'], project=r['project'], incident_date=dd(r['date']),
        chain=r['chain'], address=r['address'],
        bucket='multi_contract' if r['logic_scope']=='multi_contract_logic' else 'single_contract',
        category=r['category'], logic_scope=r['logic_scope'], verification_tier=r['tier'],
        static_package_ready=r['ready'], in_locked_baseline=r['in_locked_baseline'],
        formal_confirmed='False', saved_compile_passed=r['compile_ok'], compiler=r['compiler'],
        labeled_path=lp(r), labeled_sha256=r['sha256'],
        original_source_files=r['nfiles'], original_source_available=bool(r['root_dir']),
        case_id=r['case_id'], case_scope=r['case_scope'], date_source=r['date_source'],
        poc_url=r['poc_url'], notion_url=r['notion'])
def w(name, recs, c=cols):
    with open(os.path.join(CD,name),'w',newline='',encoding='utf-8') as f:
        wr=csv.DictWriter(f,fieldnames=c); wr.writeheader()
        for x in recs: wr.writerow({k:x.get(k,'') for k in c})
    print('  %-34s %3d dong'%(name,len(recs)))

allr=[rec(r) for r in sorted(rows,key=lambda z:(z['date'],z['sample_id']))]
print('csv/:')
w('index_all.csv', allr)
w('single_contract.csv',[x for x in allr if x['bucket']=='single_contract'])
w('multi_contract.csv',[x for x in allr if x['bucket']=='multi_contract'])
w('unclassified.csv',[x for x in allr if not x['category']])

# labels_status.csv
lc=['sample_id','project','incident_date','category','verification_tier','static_package_ready',
    'in_locked_baseline','formal_confirmed','has_statement_label','has_function_label','blocker_reason']
blk={r['sample_id']:r['reason'] for r in csv.DictReader(open('report/manual_gt_round2_2026-12-09/cases_265.csv'))}
fn=set()
for c in json.load(open('report/manual_gt_round2_2026-12-09/ready_function_gt.json'))['contracts']:
    m=re.search(r'/([a-z]+)/(0x[0-9a-fA-F]+)/',c['source']['path'])
    if m: fn.add('%s_%s.sol'%(m.group(1),m.group(2).lower()))
ls=[dict(sample_id=r['sample_id'],project=r['project'],incident_date=dd(r['date']),
         category=r['category'],verification_tier=r['tier'],static_package_ready=r['ready'],
         in_locked_baseline=r['in_locked_baseline'],formal_confirmed='False',
         has_statement_label=r['sample_id'] in sp, has_function_label=r['sample_id'] in fn,
         blocker_reason=('' if r['ready']=='True' else blk.get(r['sample_id'],'')[:200]))
    for r in sorted(rows,key=lambda z:(z['tier'],z['sample_id']))]
w('labels_status.csv', ls, lc)

# by_category.csv
cc=['category','total','single_contract','multi_contract','ready','locked_baseline','compile_passed','unverified']
agg=defaultdict(lambda: Counter())
for r in rows:
    k=r['category'] or '(chua phan loai)'
    agg[k]['total']+=1
    agg[k]['multi_contract' if r['logic_scope']=='multi_contract_logic' else 'single_contract']+=1
    if r['ready']=='True': agg[k]['ready']+=1
    if r['in_locked_baseline']: agg[k]['locked_baseline']+=1
    if r['compile_ok']=='True': agg[k]['compile_passed']+=1
    if r['tier']=='4_label_unverified': agg[k]['unverified']+=1
w('by_category.csv',[dict(category=k,**{x:agg[k][x] for x in cc[1:]}) for k in sorted(agg,key=lambda z:-agg[z]['total'])],cc)

# by_year.csv
yc=['year','total','ready','single_contract','multi_contract','categories']
ya=defaultdict(lambda: Counter()); ycat=defaultdict(set)
for r in rows:
    y=r['date'][:4]; ya[y]['total']+=1
    ya[y]['multi_contract' if r['logic_scope']=='multi_contract_logic' else 'single_contract']+=1
    if r['ready']=='True': ya[y]['ready']+=1
    if r['category']: ycat[y].add(r['category'])
w('by_year.csv',[dict(year=y,total=ya[y]['total'],ready=ya[y]['ready'],
    single_contract=ya[y]['single_contract'],multi_contract=ya[y]['multi_contract'],
    categories=len(ycat[y])) for y in sorted(ya)],yc)

# multi_contract_cases.csv
V2=json.load(open('dataset_v2/dataset.json')); CASES={c['case_id']:c for c in V2['cases']}
mc=defaultdict(list)
for r in rows:
    if r['logic_scope']=='multi_contract_logic': mc[r['case_id']].append(r)
mcc=['case_id','project','incident_date','category','contracts_in_dataset','targets','related',
     'component_package_complete','missing_component_count','poc_path','folder']
recs=[]
for cid,g in sorted(mc.items(),key=lambda kv:min(x['date'] for x in kv[1])):
    cs=CASES.get(cid,{})
    cat=next((x['category'] for x in sorted(g,key=lambda z:z['sample_id']) if x['category']),'')
    folder=os.path.dirname(os.path.dirname(sorted(g,key=lambda z:z['sample_id'])[0]['out_dir']))
    recs.append(dict(case_id=cid,project='; '.join(cs.get('project_names') or []),
        incident_date=dd(min(x['date'] for x in g)),category=cat,contracts_in_dataset=len(g),
        targets=sum(1 for x in g if x['category'] or x['n_findings']>0),
        related=sum(1 for x in g if not (x['category'] or x['n_findings']>0)),
        component_package_complete=cs.get('component_package_complete'),
        missing_component_count=len(cs.get('component_requirements') or []),
        poc_path=(cs.get('poc') or {}).get('path',''),folder=folder))
w('multi_contract_cases.csv',recs,mcc)
