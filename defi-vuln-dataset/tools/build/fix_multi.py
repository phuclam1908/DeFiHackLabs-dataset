import json, os, re, shutil, glob
REPO='/home/plam/Downloads/defi-dataset/DeFiHackLabs-dataset'; os.chdir(REPO)
rows=json.load(open('/tmp/claude-1000/s/905473716847/scratchpad/build/rows2.json'))
d=json.load(open('dataset_v2/dataset.json')); CASES={c['case_id']:c for c in d['cases']}
mc=[r for r in rows if r['logic_scope']=='multi_contract_logic']
moved=0
for r in mc:
    old=r['out_dir']                       # .../related/<addr>  hoặc .../target/<addr>
    parent=os.path.dirname(os.path.dirname(old))
    new=os.path.join(parent,'target',os.path.basename(old))
    if old!=new:
        os.makedirs(os.path.dirname(new),exist_ok=True)
        shutil.move(old,new); moved+=1
    r['out_dir']=new
    m=json.load(open(os.path.join(new,'meta.json'))); m['role']='target'
    m['role_note']=('Contract duoc gan co la target cua vu. Cac contract lien quan can de chung minh '
                    'chua co source trong dataset: xem ../../related/README.md va case.json.')
    json.dump(m,open(os.path.join(new,'meta.json'),'w'),ensure_ascii=False,indent=1)
# dọn thư mục related rỗng + viết README
for cd in sorted(glob.glob('dataset/multi_contract/*/*/')):
    rel=os.path.join(cd,'related')
    if os.path.isdir(rel):
        for x in os.listdir(rel):
            p=os.path.join(rel,x)
            if os.path.isdir(p) and not os.listdir(p): os.rmdir(p)
        if not os.listdir(rel): os.rmdir(rel)
    cj=os.path.join(cd,'case.json')
    if not os.path.isfile(cj): continue
    c=json.load(open(cj))
    tg=sorted(os.listdir(os.path.join(cd,'target'))) if os.path.isdir(os.path.join(cd,'target')) else []
    c['targets']=tg; c['related']=[]
    c['related_contracts_status']='khong co trong dataset; xem missing_components'
    json.dump(c,open(cj,'w'),ensure_ascii=False,indent=1)
    os.makedirs(os.path.join(cd,'related'),exist_ok=True)
    req=c.get('missing_components') or []
    L=['# Contract lien quan — CHUA CO trong dataset','',
       'Vu nay can them contract khac moi chung minh duoc lo hong, nhung source cua chung',
       'chua duoc thu thap. Thu muc nay co chu dinh de trong.','',
       '- Vu: `%s`'%c.get('case_id'),'- Ngay: %s'%c.get('incident_date'),
       '- Contract target da co: %d (%s)'%(len(tg),', '.join(tg) or '-'),'',
       '## Can bo sung','']
    for q in req:
        L.append('- `%s`'%q.get('sample_id',''))
        if q.get('description'): L.append('  - %s'%q['description'])
        if q.get('status'): L.append('  - trang thai: %s'%q['status'])
    if not req: L.append('(chua ghi yeu cau component)')
    L+=['','> Thu muc con dat ten theo **dia chi contract**, khong theo ten du an,',
        '> de path khong tiet lo dau hieu nhan dang.','']
    open(os.path.join(cd,'related','README.md'),'w',encoding='utf-8').write('\n'.join(L))
print('đã chuyển sang target/:',moved)
json.dump(rows,open('/tmp/claude-1000/s/905473716847/scratchpad/build/rows2.json','w'),ensure_ascii=False,indent=1)
