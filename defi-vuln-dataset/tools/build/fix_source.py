import json, os, shutil, glob
REPO='/home/plam/Downloads/defi-dataset/DeFiHackLabs-dataset'; os.chdir(REPO)
rows=json.load(open('/tmp/claude-1000/s/905473716847/scratchpad/build/rows2.json'))
KEEP=['ContractName','CompilerVersion','CompilerType','OptimizationUsed','Runs',
      'EVMVersion','Library','LicenseType','Proxy','Implementation','ContractFileName']
tot=0; nocfg=0; nosrc=0
for r in rows:
    dst=r['out_dir']; sd=os.path.join(dst,'source')
    if os.path.isdir(sd): shutil.rmtree(sd)
    rd=r['root_dir']
    if not rd: nosrc+=1; continue
    n=0
    for p in sorted(glob.glob(os.path.join(rd,'**','*.sol'), recursive=True)):
        rel=os.path.relpath(p, rd)
        tgt=os.path.join(sd, rel)
        os.makedirs(os.path.dirname(tgt), exist_ok=True)
        shutil.copy2(p, tgt); n+=1
    tot+=n
    cfg=os.path.join(rd,'config.json')
    out={}
    if os.path.isfile(cfg):
        try:
            d=json.load(open(cfg))
            out={k:d.get(k) for k in KEEP if d.get(k) not in (None,'')}
        except Exception: pass
    icfg=os.path.join(rd,'implementation','config.json')
    if os.path.isfile(icfg):
        try:
            d=json.load(open(icfg))
            out['implementation']={k:d.get(k) for k in KEEP if d.get(k) not in (None,'')}
        except Exception: pass
    if out: json.dump(out, open(os.path.join(dst,'compiler.json'),'w'), ensure_ascii=False, indent=1)
    else: nocfg+=1
    m=json.load(open(os.path.join(dst,'meta.json')))
    m['original_source_files_copied']=n
    m['original_source_available']=True
    json.dump(m, open(os.path.join(dst,'meta.json'),'w'), ensure_ascii=False, indent=1)
print('tổng file source copy :',tot)
print('không có root dir     :',nosrc)
print('không có config.json  :',nocfg)
