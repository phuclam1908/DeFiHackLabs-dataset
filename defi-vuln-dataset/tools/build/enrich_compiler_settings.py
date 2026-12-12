import csv, json, os, glob, re
WS='/home/plam/Downloads/defi-dataset'
SRC=os.path.join(WS,'DeFiHackLabs-dataset')
NEW=os.path.join(WS,'defi-vuln-dataset')
rootdirs={}
for d in glob.glob(os.path.join(SRC,'*','*@0x*')):
    ch,ad=os.path.basename(d).split('@')
    rootdirs[(ch,ad.lower())]=d
rows=list(csv.DictReader(open(os.path.join(NEW,'csv/index_all.csv'),encoding='utf-8')))
n_via=0; n_up=0; n_nocfg=0
for r in rows:
    sdir=os.path.join(NEW,os.path.dirname(os.path.dirname(r['labeled_path'])))
    rd=rootdirs.get((r['chain'],r['address'].lower()))
    if not rd: n_nocfg+=1; continue
    cfg=os.path.join(rd,'config.json')
    if not os.path.isfile(cfg): n_nocfg+=1; continue
    try: d=json.load(open(cfg,encoding='utf-8'))
    except Exception: n_nocfg+=1; continue
    sc=d.get('SourceCode') or ''
    st=None
    if sc[:2]=='{{':
        try: st=json.loads(sc[1:-1]).get('settings') or {}
        except Exception: st=None
    cj=os.path.join(sdir,'compiler.json')
    out=json.load(open(cj,encoding='utf-8')) if os.path.isfile(cj) else {}
    if st is not None:
        opt=st.get('optimizer') or {}
        out['viaIR']=bool(st.get('viaIR'))
        if 'enabled' in opt: out['settings_optimizer_enabled']=bool(opt.get('enabled'))
        if 'runs' in opt:    out['settings_optimizer_runs']=opt.get('runs')
        if st.get('evmVersion'): out['settings_evm_version']=st.get('evmVersion')
        out['settings_source']='etherscan_standard_json'
        if out['viaIR']: n_via+=1
    else:
        out['viaIR']=False
        out['settings_source']='etherscan_flat_fields'
    json.dump(out,open(cj,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    n_up+=1
print('cập nhật compiler.json :',n_up)
print('  viaIR = true         :',n_via)
print('không có config gốc    :',n_nocfg)
