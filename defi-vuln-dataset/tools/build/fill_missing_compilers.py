import csv, json, os, re, glob
WS='/home/plam/Downloads/defi-dataset'
SRC=os.path.join(WS,'DeFiHackLabs-dataset'); NEW=os.path.join(WS,'defi-vuln-dataset')
# receipt: sample_id -> (version, flags)
rec={}
for f in glob.glob(os.path.join(SRC,'dataset_bundles_2026-12-05','*','prior_compile_report.csv')):
    for r in csv.DictReader(open(f,encoding='utf-8')):
        sid=r.get('sample_id') or ''
        if sid and r.get('compiler_version'):
            rec.setdefault(sid,(r['compiler_version'],r.get('compiler_flags') or ''))
idx={r['sample_id']:r for r in csv.DictReader(open(os.path.join(NEW,'csv/index_all.csv'),encoding='utf-8'))}
done=[]
for sid,row in idx.items():
    sdir=os.path.join(NEW,os.path.dirname(os.path.dirname(row['labeled_path'])))
    cj=os.path.join(sdir,'compiler.json')
    cur=json.load(open(cj,encoding='utf-8')) if os.path.isfile(cj) else {}
    if re.search(r'\d+\.\d+\.\d+', cur.get('CompilerVersion') or ''):
        continue                                  # đã có compiler
    if sid not in rec:
        continue
    ver,flags=rec[sid]
    out=dict(cur)
    out['CompilerVersion']='v'+ver
    out['CompilerType']='solc'
    out['OptimizationUsed']='1' if '--optimize' in flags else '0'
    m=re.search(r'--optimize-runs\s+(\d+)',flags)
    out['Runs']=m.group(1) if m else '200'
    m=re.search(r'--evm-version\s+(\S+)',flags)
    out['EVMVersion']=m.group(1) if m else 'Default'
    out['viaIR']='--via-ir' in flags
    out['settings_source']='bundle_prior_compile_receipt'
    out['settings_note']='CompilerVersion va flag lay tu dataset_bundles_2026-12-05/*/prior_compile_report.csv; khong co config.json goc cho mau nay.'
    os.makedirs(sdir,exist_ok=True)
    json.dump(out,open(cj,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    done.append((row['project'],ver,flags[:50]))
print('điền được',len(done),'mẫu:')
for p,v,f in done: print('  %-16s %-8s %s'%(p[:16],v,f))
