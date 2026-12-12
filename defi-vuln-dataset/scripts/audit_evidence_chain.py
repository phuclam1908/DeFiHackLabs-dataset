"""Offline audit of Notion -> PoC -> verified source -> location, for 265 IDs.

This builds review artifacts only. It does not change labels or execute compilers,
exploits, RPC calls, crawlers or repository publication operations.
"""
import collections
import csv
import gzip
import hashlib
import json
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlparse


def build(root, out):
    ROOT = Path(root).resolve()
    OUT = Path(out).resolve()
    BUNDLES = ROOT / 'dataset_bundles_2026-12-05'
    sys.path.insert(0, str(ROOT / '_tools'))
    sys.path.insert(0, str(ROOT))
    import clean_notion_marked as clean
    import crawl
    from validate_historical_bindings import validate as validate_bindings
    from validate_proposal_binding import source_binding_scope, validate_legacy
    from build_notion_taxonomy_proposal import REQUIRED_INDIRECT_IDS
    from solidity_locations import abi_selectors

    def load(p):
        return json.loads(p.read_text(encoding='utf-8-sig'))

    def sha(b):
        return hashlib.sha256(b).hexdigest()

    def encoded(x):
        return (json.dumps(x, ensure_ascii=False, indent=2)+'\n').encode()

    def short(x):
        return re.sub(r'\s+', ' ', x or '').strip()

    def page_id(url):
        s = re.sub('[^0-9a-f]', '', (url or '').rstrip('/').split('/')[-1].split('?')[0].lower())
        return f'{s[:8]}-{s[8:12]}-{s[12:16]}-{s[16:20]}-{s[20:32]}' if len(s)==32 else None

    snap_path = ROOT/'report/evidence_expansion_2026-12-06/inputs.json.gz'
    snap = json.loads(gzip.decompress(snap_path.read_bytes()))
    old_inputs = load(ROOT/'smartbugs_format/notion_marked_evidence/inputs.json')
    originals = {c['name']:c for c in load(BUNDLES/'01_verified/provenance.json')['original_clean_records']}
    reviews = {c['sample_id']:c for c in load(ROOT/'report/notion_taxonomy_2026-12-06/review.json')['cases']}
    pr2_reviews = {c['sample_id']:c for c in load(ROOT/'report/semantic_review_2026-12-06/review.json')['cases']}
    bindings = validate_bindings(load(ROOT/'report/notion_taxonomy_2026-12-06/historical_bindings_raw.json'), REQUIRED_INDIRECT_IDS)
    legacy = validate_legacy(load(ROOT/'report/notion_taxonomy_2026-12-06/legacy_binding_relations.json'))
    aux_path=ROOT/'report/evidence_chain_2026-12-09/offline_auxiliary.json.gz'
    aux=json.loads(gzip.decompress(aux_path.read_bytes()))
    tree=aux['github_tree']
    tree_by_path={x['path']:x for x in tree['tree'] if x['type']=='blob'}
    live_tree=aux['live_github_tree']
    if live_tree['truncated'] is not False:
        raise ValueError('Incomplete retained GitHub tree')
    live_files={x['path']:x['sha'] for x in live_tree['files']}
    readmes=aux['github_readme_sections']
    collection_rows=aux['notion_collection_rows']

    manifests = {b:load(BUNDLES/b/'manifest.json') for b in ['01_verified','02_ai_labels_need_verification','03_missing_evidence_manual_review']}
    final_ids = set()
    for e in load(BUNDLES/'01_verified/final.json'):
        ps=Path(e['path']).parts
        final_ids.add(ps[-3]+'_'+ps[-2]+'.sol')
    selected = {k:v for k,v in snap['cases'].items() if v['bucket'] in manifests}
    assert len(selected)==265 and set(selected)==set(reviews)
    incident_ids = collections.defaultdict(list)
    for sid,cap in selected.items():
        incident_ids[cap['poc_key']].append(sid)

    protected = {str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in ROOT.rglob('*.json')
                 if p.name in {'final.json','manifest.json'} and OUT not in p.parents}
    for p in BUNDLES.glob('**/ground_truth*.json'):
        protected[str(p.relative_to(ROOT))]=sha(p.read_bytes())
    for cap in selected.values():
        p=BUNDLES/cap['bucket']/cap['metadata']['contract_path']
        protected[str(p.relative_to(ROOT))]=sha(p.read_bytes())

    def resolve_poc_link(url, poc_key):
        """Record resolution in retained snapshots, never assert current web availability."""
        url=unquote(url.strip())
        if 'github.com/SunWeb3Sec/DeFiHackLabs' not in url:
            return None
        p=urlparse(url)
        if '/src/test/' in p.path:
            stated='src/test/'+p.path.split('/src/test/',1)[1]
            if stated==poc_key:
                return {'url':url,'status':'direct_test_path','resolved':poc_key}
            same=[k for k in tree_by_path if Path(k).name.lower()==Path(stated).name.lower() and k.startswith('src/test/')]
            if len(same)==1 and same[0]==poc_key:
                return {'url':url,'status':'relocated_test_path_same_unique_filename','stated_path':stated,'resolved':poc_key}
            renamed={
                'src/test/FDP_exp.t.sol':'src/test/2023-02/FDP_exp.sol',
                'src/test/MBC_exp.sol':'src/test/2022-11/MBC_ZZSH_exp.sol',
                'src/test/2024-04/Chainge_exp.sol':'src/test/2024-04/ChaingeFinance_exp.sol',
                'src/test/ULME.sol':'src/test/2022-10/ULME_exp.sol',
            }
            sections=[s for s in readmes if poc_key in s['poc_paths']]
            if renamed.get(stated)==poc_key and sections:
                return {'url':url,'status':'stale_test_filename_corrected_by_cached_incident_readme','stated_path':stated,'resolved':poc_key,'sections':sections}
            return {'url':url,'status':'different_or_unresolved_test_path','stated_path':stated,'resolved':None}
        anchor=p.fragment.lower()
        if anchor:
            matches=[s for s in readmes if s['slug'].lower()==anchor or s['slug'].lower().startswith(anchor)]
            exact=[s for s in matches if poc_key in s['poc_paths']]
            if exact:
                return {'url':url,'status':'readme_anchor_resolved_in_cached_section','resolved':poc_key,'sections':exact}
            same_date=[s for s in readmes if s['date']==anchor[:8] and poc_key in s['poc_paths']]
            if same_date:
                return {'url':url,'status':'stale_readme_anchor_resolved_by_incident_date_and_selected_test','resolved':poc_key,'sections':same_date}
            return {'url':url,'status':'readme_anchor_not_resolved_to_selected_test','resolved':None,'matched_sections':matches[:3],
                    'selected_test_readme_sections':[s for s in readmes if poc_key in s['poc_paths']]}
        return {'url':url,'status':'repository_link_without_specific_test','resolved':None}

    parsed_cache={}
    def parsed_source(raw):
        digest=sha(raw)
        if digest in parsed_cache:
            return parsed_cache[digest]
        text=raw.decode('utf-8')
        tokens,owners,funcs=clean.scopes(text)
        vals=[t[0] for t in tokens]
        starts=collections.defaultdict(list)
        for i,v in enumerate(vals):
            starts[v].append(i)
        from bundle_runtime import header_lines
        data={'text':text,'lines':text.splitlines(),'tokens':tokens,'values':vals,'owners':owners,'functions':funcs,'starts':starts,'headers':header_lines(text)}
        parsed_cache[digest]=data
        return data

    def owner_for_line(data,n):
        ts=data['tokens']
        return next((c for c in data['owners'] if ts[c['start']][1]<=n<=ts[c['end']][1]),None)

    def match_marker(marker,data,allowed):
        needle=[t[0] for t in clean.lex(marker.get('snippet_code',''))]
        if not needle:
            return []
        # Very short fragments can be common. Keep all matches and mark ambiguity.
        spans=[f for f in data['functions'] if not marker.get('function') or f['name']==marker.get('function')]
        hits=[]
        for i in data['starts'].get(needle[0],[]):
            if data['values'][i:i+len(needle)]!=needle:
                continue
            funcs=[f for f in spans if f['start']<=i<=f['end']]
            if marker.get('function') and not funcs:
                continue
            f=funcs[0] if funcs else None
            n=data['tokens'][i][1]
            owner=f['owner'] if f else owner_for_line(data,n)
            scope='target_or_inherited' if owner and owner['name'] in allowed else 'other_owner_in_same_flattened_source' if owner else 'unknown_owner'
            hits.append({'flatten_line':n,'flatten_end_line':data['tokens'][i+len(needle)-1][1],
                         'function':f['name'] if f else marker.get('function'),'owner':owner['name'] if owner else None,
                         'owner_kind':owner['kind'] if owner else None,'scope':scope,
                         'location_kind':'function_header' if n in data['headers'] else 'statement',
                         'code':data['lines'][n-1]})
        return hits

    def raw_location(data,n,files,source_meta):
        """Flattening preserves source line counts, including removed import lines."""
        candidates=[]
        for i,line in enumerate(data['lines'],1):
            if i>=n:break
            if line.startswith('// File: '):
                name=line[len('// File: '):]
                if name in files:candidates.append((i,name))
        if not candidates:return {}
        offset,name=candidates[-1];ln=n-offset;lines=files[name].splitlines()
        if not 1<=ln<=len(lines):return {}
        return {'original_source_file':name,'original_source_line':ln,'original_source_code':lines[ln-1],
                'raw_to_flat_token_equal':clean.values(clean.lex(lines[ln-1]))==clean.values(clean.lex(data['lines'][n-1]))}

    def source_information(meta,orig):
        cfgpath=meta.get('config_path')
        if cfgpath and (ROOT/cfgpath).exists():
            cfg=load(ROOT/cfgpath)
            files=crawl.split_sources(cfg)
            actual=sha((ROOT/cfgpath).read_bytes())
            expected=meta.get('config_sha256') or (orig or {}).get('config_sha256')
            return files,{'kind':'verified_explorer_config','path':cfgpath,'sha256':actual,'hash_matches_record':actual==expected if expected else None,
                          'declared_contract':cfg.get('ContractName'),'proxy_flag':cfg.get('Proxy'),'implementation_field':cfg.get('Implementation')}
        if orig and orig.get('raw_source_paths'):
            files={name:(ROOT/p).read_text() for name,p in orig['raw_source_paths'].items()}
            return files,{'kind':'retained_historical_verified_source','files':orig['raw_source_paths'], 'metadata':orig.get('replacement_metadata')}
        return {},{'kind':'no_retained_source_metadata'}

    cross_projects={
        'GMX':'OrderBook, PositionManager và Vault phối hợp; trạng thái short-price nằm ở Vault.',
        'CAROLProtocol':'Callback đổi reserve AMM trước khi CAROL tính LP cần rút.',
        'ORB':'ORBCore callback trước Token.burnLP; trạng thái pool/token nằm ở contract khác.',
        'BurgerSwap':'Platform callback cho phép đổi reserve của pool trước khi outer swap dùng amounts đã tính.',
        'XSDWETHpool':'Router chuyển ETH trước XSD.burnpoolXSD; callback đổi state của XSDWETHpool.',
        'Orion Protocol':'Exchange gọi module swap; callback reenter depositAsset của Exchange.',
        'GoodDollar':'FundManager callback làm thay đổi Reserve/GDX trước mintUBI.',
        'Omni NFT':'Pool gọi nToken.burn; NFT callback reenter borrow/liquidation của Pool.',
        'Rari Capital':'cToken chuyển ETH trước cập nhật debt; callback gọi Comptroller.exitMarket.',
        'PancakeBunny':'Vault/Minter dùng PriceCalculator và reserve LP; cần ngữ cảnh định giá nhiều component.',
        'Revest Finance':'Revest và FNFTHandler chia sẻ chuỗi mint/callback và cập nhật ID.',
        'Conic Finance':'Curve pool callback và GenericOracleV2 cung cấp virtual_price cho Conic.',
        'Conic Finance 02':'Curve V2 pool và oracle ngoài source đích liên quan nguyên nhân.',
        'Sturdy Finance':'Curve read-only reentrancy và PriceOracle ngoài LendingPool.',
        'Hopelend':'Lỗi rounding burn ở HToken ngoài Pool.sol.',
        'Raft_fi':'ERC20Indexable rcbETH-c được triển khai riêng với PositionManager.',
        'Yearn YDai':'Slippage protection thiếu trong StrategyDAICurve ngoài yVault.',
        'MahaLend':'Burn rounding thực thi trong AToken ngoài Pool.sol.',
        'BabySwap':'Phải kiểm BabySwapRouter; SwapMining có onlyRouter.',
        'AlpsCon':'Registry whitelist và migrate giữa V6/V9 cần nhiều component.'
    }

    cases=[];mapping_rows=[];definition_rows=[];link_rows=[];source_errors=[]
    for number,(sid,cap) in enumerate(sorted(selected.items()),1):
        if number==1 or number%25==0:
            print(f'Auditing {number}/265: {cap["metadata"]["project"]}',flush=True)
        bucket=cap['bucket'];meta=manifests[bucket]['cases'][sid];review=reviews[sid];orig=originals.get(sid)
        src=BUNDLES/bucket/meta['contract_path'];raw=src.read_bytes();data=parsed_source(raw)
        files,source_meta=source_information(meta,orig)
        allowed=set(); todo=[meta.get('source_contract_name') or (orig or {}).get('source_contract_name')]
        by_name={c['name']:c for c in data['owners']}
        while todo:
            name=todo.pop()
            if not name or name in allowed:
                continue
            allowed.add(name)
            if name in by_name:
                todo.extend(by_name[name]['bases'])
        # Retain all declarations: one .sol file can contain many contracts/interfaces.
        for c in data['owners']:
            definition_rows.append({'sample_id':sid,'project':meta['project'],'name':c['name'],'kind':c['kind'],
                                    'bases':c['bases'],'flatten_line':data['tokens'][c['start']][1],
                                    'in_selected_target_inheritance':c['name'] in allowed})
        page=snap['pages'].get(cap.get('page_id'))
        if not page and orig:
            page=old_inputs['pages'].get(page_id(orig['notion']))
        poc=snap['pocs'][cap['poc_key']]
        pb=poc['text'].encode();blob=hashlib.sha1(b'blob '+str(len(pb)).encode()+b'\0'+pb).hexdigest()
        poc_integrity=sha(pb)==poc['sha256'] and blob==poc['git_blob_sha']==poc['tree_blob_sha']
        collection=(page or {}).get('collection',{})
        normalize=lambda t:re.sub('[^a-z0-9]','',(t or '').lower())
        collection_candidates=[]
        if not page:
            for r in collection_rows:
                if normalize(r['Title'])==normalize(meta['project']) or Path(cap['poc_key']).name.lower() in r['POC'].lower():
                    collection_candidates.append({**r,'url':'https://web3sec.notion.site/'+r['page_id'].replace('-',''),
                                                  'status':'candidate_only_not_assigned; name/PoC/date must be reconciled'})
        links=set()
        if page:
            links.update(u for b in page['blocks'] for u in b.get('links',[]))
            links.update(re.findall(r'https?://[^\s<>"\']+',collection.get('POC','')))
        github_refs=sorted(u for u in links if 'github.com/SunWeb3Sec/DeFiHackLabs' in u)
        link_resolutions=[resolve_poc_link(u,cap['poc_key']) for u in github_refs]
        link_resolutions=[x for x in link_resolutions if x]
        poc_link_resolved=any(x['resolved']==cap['poc_key'] for x in link_resolutions)
        for x in link_resolutions:
            link_rows.append({'sample_id':sid,'project':meta['project'],**x})
        codeblocks=list(clean.code_blocks(page)) if page else []
        # If headings were absent, retain code blocks but label their context as unspecified.
        code_context='vulnerable_code_section'
        if page and not codeblocks:
            codeblocks=[b for b in page['blocks'] if b['type']=='code']
            code_context='unspecified_code_block_section'
        narrative=[]
        if page:
            for b in page['blocks']:
                if b['type'] not in {'text','page'}:continue
                text=b['text'].strip()
                if text and not re.match(r'^(?:https?://|Attack\s*(?:tx|transaction)|Analysis\s*:)',text,re.I):
                    narrative.append(b)
        image_blocks=[{'block_id':b['id'],'caption':b['text'],'retained_links':b.get('links',[])} for b in (page or {}).get('blocks',[]) if b['type']=='image']
        source_comments=clean.source_comments({'flat.sol':data['text']})
        markers=[]
        for block in codeblocks:
            for m in clean.explicit_markers(block,source_comments):
                if m.get('snippet_code'):
                    markers.append(m)
        stored_markers=orig.get('markers',[]) if orig else []
        maps=[]
        if stored_markers:
            for m in stored_markers:
                n=m.get('flatten_line');rp=m.get('raw_source_path');snippets=[b for b in page['blocks'] if b['id']==m.get('block_id')] if page else []
                b=snippets[0] if snippets else None
                annotation_in_cache=bool(b and 1<=m['snippet_line']<=len(b['text'].splitlines()) and b['text'].splitlines()[m['snippet_line']-1]==m['annotation'])
                flatten_match=bool(n and 1<=n<=len(data['lines']) and data['lines'][n-1]==m.get('flatten_code'))
                raw_matches=[]
                for loc in m.get('matches',[]):
                    if rp and (ROOT/rp).exists():
                        source_lines=(ROOT/rp).read_text().splitlines();ln=loc.get('source_line',0)
                        raw_matches.append(bool(1<=ln<=len(source_lines) and source_lines[ln-1]==m.get('source_code')))
                o=owner_for_line(data,n) if n else None
                hit={'flatten_line':n,'raw_source_path':rp,'raw_source_line':m.get('matches',[{}])[0].get('source_line'),
                     'function':m.get('function'),'owner':o['name'] if o else None,'owner_kind':o['kind'] if o else None,
                     'scope':'target_or_inherited' if o and o['name'] in allowed else 'other_owner_in_same_flattened_source',
                     'location_kind':'function_header' if n in data['headers'] else 'statement','code':data['lines'][n-1] if n else None}
                maps.append({'block_id':m.get('block_id'),'notion_snippet_line':m['snippet_line'],'annotation':m['annotation'],
                             'function':m.get('function'),'mapping_method':m.get('match_status'),
                             'annotation_matches_cached_block':annotation_in_cache,'flatten_text_matches':flatten_match,
                             'raw_text_matches':bool(raw_matches) and all(raw_matches),'mapping_reason':m.get('mapping_reason'), 'hits':[hit]})
        else:
            for m in markers:
                hits=match_marker(m,data,allowed)
                for h in hits:h.update(raw_location(data,h['flatten_line'],files,source_meta))
                maps.append({'block_id':m.get('block_id'),'notion_snippet_line':m.get('snippet_line'),
                             'annotation':m.get('annotation'),'function':m.get('function'),
                             'mapping_method':'fresh_token_matching','hits':hits})
            # A complete unmarked code fragment under the vulnerable-code heading is
            # still a concrete Notion code point. Require a unique full token match;
            # do not pick a convenient line from a mostly mismatching fragment.
            for b in codeblocks:
                if re.search(r'\bfunction\s+\w+\s*\(',b['text']):continue
                token_values=clean.values(clean.lex(b['text']))
                if len(token_values)<8:continue
                hits=match_marker({'snippet_code':b['text'],'function':None},data,allowed)
                if len(hits)==1:
                    for h in hits:h.update(raw_location(data,h['flatten_line'],files,source_meta))
                    maps.append({'block_id':b['id'],'notion_snippet_line':1,'annotation':b['text'],
                                 'function':hits[0].get('function'),'mapping_method':'unique_full_unmarked_vulnerable_snippet',
                                 'hits':hits})
        fn_evidence=[]
        for b in codeblocks:
            for m in re.finditer(r'\bfunction\s+([A-Za-z_]\w*)\s*\(',b['text']):
                fn_evidence.append({'name':m[1],'block_id':b['id'],'origin':code_context,'snippet_line':b['text'].count('\n',0,m.start())+1})
        # Read the actual Notion explanatory text, not only its short collection title.
        # The vocabulary comes from source declarations; evidence records retain the
        # exact block/quote. Generic prose such as "Manipulation (reentrancy)" is not a function.
        fn_names={f['name'] for f in data['functions']}
        generic={'if','for','while','require','returns','return','address','uint','uint256','bool','string','emit'}
        for b in narrative:
            text=b['text']
            names=set(re.findall(r'\b([A-Za-z_]\w*)\s*\(',text))-generic
            names={name for name in names if name in fn_names or re.search(r'\b'+re.escape(name)+r'\(\s*\)',text) or re.search(r'\.\s*'+re.escape(name)+r'\s*\(',text)}
            named_by_function_cue=set(re.findall(r'\bfunction\s+[`"\']?([A-Za-z_]\w*)',text,re.I))
            named_by_function_cue.update(re.findall(r'\b([A-Za-z_]\w*)[`"\']?\s+functions?\b',text,re.I))
            named_by_function_cue-= {'in','on','that','which','called','calls','is','was','and','the','a','public','external','internal','private','vulnerable','callback','callbacks'}
            named_by_function_cue={name for name in named_by_function_cue if name in fn_names or name.startswith('_') or re.search(r'[a-z][A-Z]',name) or re.search(r'[`"\']'+re.escape(name)+r'[`"\']',text)}
            names.update(named_by_function_cue)
            words=set(re.findall(r'\b[A-Za-z_]\w*\b',text))
            names.update(name for name in fn_names & words if name.startswith('_') or re.search(r'[a-z][A-Z]',name))
            for name in sorted(names):
                if name in {'fallback','receive','totalSupply','balanceOf','ownerOf'} and not re.search(r'\b'+re.escape(name)+r'\s*\(',text):continue
                fn_evidence.append({'name':name,'block_id':b['id'],'origin':'notion_explanatory_text',
                                    'snippet_line':None,'quote':text[:2500]})
        # A vulnerable-section snippet can be an attacker harness. Preserve called
        # victim methods independently of helper declarations such as attackTx1.
        for b in codeblocks:
            called=set(re.findall(r'\.\s*([A-Za-z_]\w*)\s*(?:\{[^{}]*\})?\s*\(',b['text']))
            for name in sorted(called & fn_names):
                fn_evidence.append({'name':name,'block_id':b['id'],'origin':'called_method_in_notion_code_section','snippet_line':None})
        for m in maps:
            if m.get('function') and not any(f['name']==m['function'] for f in fn_evidence):
                fn_evidence.append({'name':m['function'],'block_id':m['block_id'],'origin':'explicit_annotation','snippet_line':m['notion_snippet_line']})
        fn_matches=[]
        for name in sorted({f['name'] for f in fn_evidence}):
            hits=[]
            for f in data['functions']:
                if f['name']!=name:
                    continue
                o=f['owner'];scope='target_or_inherited' if o and o['name'] in allowed else 'other_owner_in_same_flattened_source'
                hits.append({'flatten_line':f['line'],'owner':o['name'] if o else None,'owner_kind':o['kind'] if o else None,'scope':scope,
                             **raw_location(data,f['line'],files,source_meta)})
            fn_matches.append({'name':name,'evidence':[f for f in fn_evidence if f['name']==name],'hits':hits})
        numeric_refs=[]
        for u in sorted(links):
            m=re.search(r'#(?:code#)?(?:F(\d+)#)?L(\d+)',u,re.I)
            if m:
                numeric_refs.append({'url':u,'file_index':int(m[1]) if m[1] else None,'line':int(m[2]),'source_address':clean.source_address(u)})
        selectors=sorted({m.lower() for b in narrative+codeblocks for m in re.findall(r'\b0x[0-9a-fA-F]{8}\b',b['text'])})
        selector_resolutions=[]
        if selectors and source_meta.get('kind')=='verified_explorer_config':
            cfg=load(ROOT/source_meta['path'])
            abi=cfg.get('ABI')
            if isinstance(abi,str):
                try:abi=json.loads(abi)
                except json.JSONDecodeError:abi=None
            if isinstance(abi,list):
                selector_map=abi_selectors(abi)
                for selector in selectors:
                    entries=selector_map.get(selector,[])
                    selector_resolutions.append({'selector':selector,'verified_abi_matches':entries})
                    for entry in entries:
                        name=entry['name']
                        evidence={'name':name,'block_id':None,'origin':'notion_selector_resolved_against_verified_abi',
                                  'selector':selector,'signature':entry['signature'],'snippet_line':None}
                        fn_evidence.append(evidence)
                        hits=[]
                        for f in data['functions']:
                            if f['name']!=name:continue
                            o=f['owner']
                            hits.append({'flatten_line':f['line'],'owner':o['name'] if o else None,
                                         'owner_kind':o['kind'] if o else None,
                                         'scope':'target_or_inherited' if o and o['name'] in allowed else 'other_owner_in_same_flattened_source',
                                         **raw_location(data,f['line'],files,source_meta)})
                        fn_matches.append({'name':name,'evidence':[evidence],'hits':hits})
        unique=[m for m in maps if len(m['hits'])==1]
        ambiguous=[m for m in maps if len(m['hits'])>1]
        unresolved=[m for m in maps if not m['hits']]
        raw_checked=[m for m in maps if 'annotation_matches_cached_block' in m]
        mapping_integrity=all(m.get('annotation_matches_cached_block') and m.get('flatten_text_matches') and m.get('raw_text_matches') for m in raw_checked)
        matched_fn=[f for f in fn_matches if f['hits']]
        matched_target_fn=[f for f in fn_matches if any(h['scope']=='target_or_inherited' for h in f['hits'])]
        if unique and len(unique)==len(maps) and mapping_integrity:
            loc_mapping='all_explicit_annotations_mapped'
        elif unique:
            loc_mapping='partial_explicit_annotation_mapping'
        elif matched_target_fn:
            loc_mapping='function_mapping_in_target_or_base'
        elif matched_fn:
            loc_mapping='function_mapping_only_in_other_owner'
        elif numeric_refs:
            loc_mapping='numeric_explorer_reference_needs_file_resolution'
        elif selectors:
            loc_mapping='function_selector_needs_abi_resolution'
        elif maps or fn_evidence:
            loc_mapping='explicit_location_not_mapped'
        else:
            loc_mapping='no_explicit_location_in_retained_notion'
        location_kind='statement_and_function' if any(m['hits'][0]['location_kind']=='statement' for m in unique) and any(m['hits'][0]['location_kind']=='function_header' for m in unique) else 'statement' if any(m['hits'][0]['location_kind']=='statement' for m in unique) else 'function' if fn_evidence or maps else 'numeric_explorer_reference' if numeric_refs else 'function_selector_reference' if selectors else 'unspecified'
        current_binding=source_binding_scope(meta,poc['text'],bindings.get(sid),legacy.get(sid))
        known_bad=review['status'].startswith('reject_')
        wrong_target=review['status'] in {'reject_wrong_target','reject_proxy_stub','reject_patched_source'}
        target_state='known_wrong_or_patched_target' if wrong_target else 'historical_relation_unresolved' if review['status']=='hold_binding' or current_binding=='unresolved_historical_relation' else 'cross_contract_scope_needs_components' if review['status']=='hold_scope' else 'candidate_target_bound_to_saved_poc'
        actual_files=len(files)
        file_units=len(re.findall(r'^// File: ',data['text'],re.M))
        owner_counts=collections.Counter(c['kind'] for c in data['owners'])
        target_declaration=by_name.get(meta.get('source_contract_name'))
        marker_libraries=sorted({h['owner'] for m in unique for h in m['hits'] if h['owner_kind']=='library' and h['scope']!='target_or_inherited'})
        foreign_owners=sorted({h['owner'] for m in unique for h in m['hits'] if h['scope']!='target_or_inherited'})
        foreign_requires_review=bool(foreign_owners) and not (sid in legacy or sid in bindings)
        raw_relation=bindings.get(sid) or legacy.get(sid)
        indirect=meta['address'].lower()!=meta['source_address'].lower() or meta.get('uses_implementation') or 'implementation' in (meta.get('config_path') or '').lower()
        if marker_libraries:
            architecture='target_with_external_library_annotation'
        elif review['status']=='reject_proxy_stub':
            architecture='proxy_stub_without_selected_logic'
        elif raw_relation:
            architecture='historical_indirect_relation_retained'
        elif indirect or source_meta.get('proxy_flag')=='1':
            architecture='proxy_or_implementation_relation_needs_historical_proof'
        elif target_declaration and target_declaration['kind']=='library':
            architecture='library_as_selected_target'
        else:
            architecture='direct_target_in_current_metadata'
        project=meta['project']
        if project in cross_projects:
            logic_scope='multi_contract_logic';scope_reason=cross_projects[project];scope_origin='explicit_saved_call_path_or_scope_assessment'
        elif review['status']=='hold_scope':
            logic_scope='multi_contract_scope_needs_review';scope_reason=review.get('evidence_gap') or review['root_cause'];scope_origin='prior_hold_scope_assessment'
        elif wrong_target or review['status']=='hold_binding':
            logic_scope='unresolved_vulnerable_target';scope_reason=review.get('evidence_gap') or review['root_cause'];scope_origin='prior_target_or_binding_assessment'
        elif review['status']=='reject_offchain_key_compromise':
            logic_scope='offchain_or_privileged_key_issue';scope_reason=review['root_cause'];scope_origin='prior_disposition'
        elif review['status'] in {'excluded_duplicate_incident','excluded_duplicate_source'}:
            logic_scope='secondary_or_duplicate_target_needs_role_review';scope_reason=review['root_cause'];scope_origin='prior_disposition_not_a_negative_label'
        elif review['status']=='proposed' or review['status']=='reject_code_contradicts_notion':
            logic_scope='single_target_logic_in_current_static_review';scope_reason='Vị trí root/control nằm trong source đích hoặc base/helper; token/router/callback bên ngoài vẫn có thể cần cho impact. Không khẳng định toàn bộ incident chỉ có một contract.';scope_origin='scope_of_saved_static_assessment'
        else:
            logic_scope='not_established_from_retained_review';scope_reason='Chưa có reconstructed call path đầy đủ trong hồ sơ giữ chờ; không tự suy single-contract từ một file flatten.';scope_origin='explicitly_unresolved'
        source_ok=sha(raw)==meta['source_sha256']==manifests[bucket]['source_files'][meta['contract_path']]
        issues=[]
        if not page:
            issues.append('NO_RETAINED_NOTION_CONTENT')
        elif location_kind=='unspecified':
            issues.append('NOTION_DOES_NOT_IDENTIFY_A_SPECIFIC_LINE_OR_FUNCTION_IN_RETAINED_CONTENT')
        if page and not github_refs:
            issues.append('NO_GITHUB_POC_LINK_IN_RETAINED_NOTION')
        elif page and not poc_link_resolved:
            issues.append('NOTION_POC_REFERENCE_NOT_RESOLVED_TO_SELECTED_TEST')
        if not source_ok:
            issues.append('SOURCE_HASH_MISMATCH')
        if not poc_integrity:
            issues.append('POC_HASH_OR_GIT_BLOB_MISMATCH')
        if loc_mapping in {'explicit_location_not_mapped','function_mapping_only_in_other_owner','numeric_explorer_reference_needs_file_resolution','function_selector_needs_abi_resolution'}:
            issues.append('NOTION_LOCATION_MAPPING_NEEDS_REVIEW')
        if ambiguous or unresolved:
            issues.append('SOME_EXPLICIT_MARKERS_AMBIGUOUS_OR_UNMATCHED')
        if not mapping_integrity:
            issues.append('STORED_MAPPING_INTEGRITY_FAILURE')
        if foreign_requires_review:
            issues.append('ANNOTATION_MATCHES_OTHER_CONTRACT_OR_LIBRARY_WITHOUT_RETAINED_RELATION')
        if wrong_target:
            issues.append('KNOWN_WRONG_PATCHED_OR_PROXY_ONLY_TARGET')
        if target_state in {'historical_relation_unresolved','cross_contract_scope_needs_components'}:
            issues.append('TARGET_BINDING_OR_COMPONENT_SCOPE_INCOMPLETE')
        if logic_scope in {'multi_contract_logic','multi_contract_scope_needs_review'}:
            issues.append('MULTI_CONTRACT_COMPONENTS_AND_CALL_EDGES_MUST_BE_RETAINED')
        if actual_files==0:
            issues.append('NO_VERIFIED_SOURCE_PACKAGE_RECONSTRUCTED')
        complete=bool(page and (maps or fn_evidence or numeric_refs) and poc_link_resolved and source_ok and poc_integrity and
                      loc_mapping in {'all_explicit_annotations_mapped','function_mapping_in_target_or_base'} and
                      target_state=='candidate_target_bound_to_saved_poc' and mapping_integrity and not foreign_requires_review)
        record={
            'number':number,'sample_id':sid,'project':project,'bucket':bucket,'in_final33':sid in final_ids,
            'in_pr2_proposal36':pr2_reviews.get(sid,{}).get('status')=='proposed','current_pr4_disposition':review['status'],
            'notion_url':meta.get('notion'),'notion_snapshot_present':bool(page),'notion_content_live_checked':False,
            'notion_collection_candidates':collection_candidates,
            'notion_type_raw':collection.get('Type'),'notion_root_cause_raw':collection.get('Root cause'),
            'notion_location_level':location_kind,'notion_function_names':sorted({f['name'] for f in fn_evidence}),
            'notion_github_poc_links':github_refs,'notion_poc_link_resolved_in_cached_evidence':poc_link_resolved,
            'poc_url':meta['poc'],'poc_key':cap['poc_key'],'poc_sha256':poc['sha256'],'poc_git_blob_integrity':poc_integrity,
            'poc_live_checked_at':live_tree['observed_at'],'poc_live_commit':live_tree['commit'],
            'poc_path_exists_at_live_commit':cap['poc_key'] in live_files,
            'poc_live_blob_equals_saved':live_files.get(cap['poc_key'])==poc['git_blob_sha'],
            'poc_immutable_url':f'https://github.com/SunWeb3Sec/DeFiHackLabs/blob/{live_tree["commit"]}/{cap["poc_key"]}' if cap['poc_key'] in live_files else None,
            'source_address':meta['source_address'],'id_address':meta['address'],'chain':meta['chain'],
            'source_explorer_url':meta['expected_source'],'source_path':str(src.relative_to(ROOT)),
            'source_contract_name':meta.get('source_contract_name') or (orig or {}).get('source_contract_name'),
            'source_sha256':sha(raw),'source_hash_integrity':source_ok,
            'saved_compile_passed':review.get('saved_compile_passed'),'saved_compile_record':review.get('saved_compile'),
            'verified_source_file_count':actual_files,'source_layout':'multi_file' if actual_files>1 else 'single_file' if actual_files==1 else 'unknown',
            'flattened_source_file_units':file_units,'contract_definition_count':owner_counts['contract'],
            'library_definition_count':owner_counts['library'],'interface_definition_count':owner_counts['interface'],
            'target_and_base_contracts':sorted(allowed),'mapping_status':loc_mapping,
            'explicit_annotation_count':len(maps),'uniquely_mapped_annotation_count':len(unique),
            'ambiguous_annotation_count':len(ambiguous),'unmatched_annotation_count':len(unresolved),
            'mapped_flatten_lines':sorted({h['flatten_line'] for m in unique for h in m['hits']}),
            'marker_mapping_methods':sorted({m['mapping_method'] for m in maps}),
            'foreign_annotation_owners':foreign_owners,'foreign_annotation_relation_needs_review':foreign_requires_review,
            'stored_marker_integrity':mapping_integrity if raw_checked else None,
            'matched_notion_functions':[f['name'] for f in matched_fn],
            'architecture':architecture,'external_library_annotation_owners':marker_libraries,
            'poc_source_binding_scope':current_binding,'target_evidence_state':target_state,
            'logic_scope':logic_scope,'logic_scope_reason':scope_reason,'logic_scope_origin':scope_origin,
            'multi_contract_components_fully_verified':False if logic_scope.startswith('multi_contract') else None,
            'description_semantics_from_prior_review':'contradicts_inherited_claim' if review['status']=='reject_code_contradicts_notion' else 'offchain_or_privileged_key_not_demonstrated_code_bug' if review['status']=='reject_offchain_key_compromise' else 'wrong_or_patched_target' if wrong_target else 'supported_static_proposal_with_remaining_evidence_limits' if review['status']=='proposed' else 'pending_or_not_reconstructed',
            'targets_in_same_poc_incident':incident_ids[cap['poc_key']], 'same_poc_target_count':len(incident_ids[cap['poc_key']]),
            'evidence_chain_complete_at_retained_location_level':complete,'missing_or_review_items':issues,
            'prior_review_evidence_gap':review.get('evidence_gap') or review.get('note',''),
            'saved_static_call_path':review.get('static_call_path'), 'source_metadata':source_meta,
            'verified_source_files':sorted(files), 'notion_poc_link_resolutions':link_resolutions,
            'notion_numeric_line_references':numeric_refs,'explicit_annotation_mappings':maps,
            'notion_function_selectors':selectors,'selector_resolutions':selector_resolutions,
            'notion_image_block_count':len(image_blocks),'notion_image_blocks':image_blocks,'notion_images_inspected':False,
            'function_mappings':fn_matches,
            'boundary':'Offline retained snapshots. Mapping proves text/function provenance, not exploit reproduction or exhaustive vulnerability/category validity. Single-file and single-target logic are separate fields.',
        }
        cases.append(record)
        for m in maps:
            for h in m['hits'] or [{}]:
                mapping_rows.append({'sample_id':sid,'project':project,'notion_url':meta.get('notion'),
                                     **{k:v for k,v in m.items() if k!='hits'},**h,'mapping_is_unique':len(m['hits'])==1})

    summary={
        'schema_version':1,'scope_cases':265,'scope_buckets':list(manifests),
        'scope':'Notion descriptions/annotations and GitHub PoC links -> retained test -> verified source -> source location, plus source packaging/deployment/logic scope.',
        'source_snapshot':str(snap_path.relative_to(ROOT)),'source_snapshot_sha256':sha(snap_path.read_bytes()),
        'notion_snapshot_present':sum(c['notion_snapshot_present'] for c in cases),
        'notion_url_present':sum(bool(c['notion_url']) for c in cases),
        'notion_collection_rows_checked_for_missing_links':len(collection_rows),
        'cases_with_additional_collection_candidates':sum(bool(c['notion_collection_candidates']) for c in cases),
        'notion_location_levels':dict(collections.Counter(c['notion_location_level'] for c in cases)),
        'notion_poc_link_resolved':sum(c['notion_poc_link_resolved_in_cached_evidence'] for c in cases),
        'poc_integrity_passed':sum(c['poc_git_blob_integrity'] for c in cases),
        'poc_paths_exist_at_live_commit':sum(c['poc_path_exists_at_live_commit'] for c in cases),
        'poc_live_blob_equals_saved':sum(c['poc_live_blob_equals_saved'] for c in cases),
        'poc_live_commit':live_tree['commit'],'poc_live_checked_at':live_tree['observed_at'],
        'source_integrity_passed':sum(c['source_hash_integrity'] for c in cases),
        'cases_with_notion_images_not_inspected':sum(c['notion_image_block_count']>0 for c in cases),
        'mapping_statuses':dict(collections.Counter(c['mapping_status'] for c in cases)),
        'source_layouts':dict(collections.Counter(c['source_layout'] for c in cases)),
        'single_file_with_multiple_contract_definitions':sum(c['source_layout']=='single_file' and c['contract_definition_count']>1 for c in cases),
        'architectures':dict(collections.Counter(c['architecture'] for c in cases)),
        'logic_scopes':dict(collections.Counter(c['logic_scope'] for c in cases)),
        'evidence_chain_complete_at_retained_location_level':sum(c['evidence_chain_complete_at_retained_location_level'] for c in cases),
        'distinct_poc_incidents':len(incident_ids),'incidents_with_multiple_selected_target_ids':sum(len(v)>1 for v in incident_ids.values()),
        'in_final33':sum(c['in_final33'] for c in cases),'in_pr2_proposal36':sum(c['in_pr2_proposal36'] for c in cases),
        'notion_live_checked':False,'compiler_run':False,'exploit_replayed':False,'rpc_queried':False,'ground_truth_changed':False,
        'rules':{
            'function_is_valid_evidence':'A Notion statement identifying a vulnerable function is retained as function-level evidence. It is not rejected merely for being a header annotation.',
            'raw_vs_flat':'Raw original line/file and flattened line are distinct. External #L references retain their original file/address and are not copied blindly into flattened GT.',
            'strict_markers':'Unique token matches, explicit owner scope and stored reviewed exceptions are recorded separately. Ambiguous matches are not auto-labeled.',
            'source_layout':'Number of verified source files, not number of deployed contracts. A single .sol may contain multiple contract/library/interface declarations.',
            'logic_scope':'Scope of retained static assessment; ordinary token/router calls and attacker callbacks alone do not make a flaw multi-contract. Proxy/library architecture and same-incident target counts are separate fields.',
            'no_notion':'No retained Notion content is a coverage gap, not proof that a public page does not exist.',
            'prior_dispositions':'Prior reject/hold/exclusion statuses are recorded as evidence context, not newly applied GT edits. Excluded duplicate incident IDs stay visible for multi-contract assembly.',
            'chain_is_not_a_ground_truth_verdict':'Text evidence can map correctly while the inherited vulnerability claim is contradicted or the target is wrong. Consult description_semantics_from_prior_review and current_pr4_disposition. The complete-chain field is not a new approved dataset.',
        },
    }
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/'audit.json').write_bytes(encoded({'summary':summary,'cases':cases}))
    (OUT/'summary.json').write_bytes(encoded(summary))
    def table(p,rows):
        if not rows:
            return
        fields=list(dict.fromkeys(k for row in rows for k in row))
        with p.open('w',encoding='utf-8-sig',newline='') as f:
            w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');w.writeheader()
            for r in rows:
                w.writerow({k:json.dumps(v,ensure_ascii=False) if isinstance(v,(dict,list)) else v for k,v in r.items()})
    compact=[{k:v for k,v in c.items() if k not in {'source_metadata','verified_source_files','saved_compile_record','notion_poc_link_resolutions','explicit_annotation_mappings','function_mappings','boundary'}} for c in cases]
    function_rows=[]
    for c in cases:
        for f in c['function_mappings']:
            for h in f['hits'] or [{}]:
                function_rows.append({'sample_id':c['sample_id'],'project':c['project'],'notion_url':c['notion_url'],
                                      'function':f['name'],'notion_evidence':f['evidence'],**h,
                                      'function_matched':bool(f['hits'])})
    table(OUT/'cases_265.csv',compact)
    table(OUT/'notion_source_mappings.csv',mapping_rows)
    table(OUT/'notion_function_mappings.csv',function_rows)
    table(OUT/'source_definitions.csv',definition_rows)
    table(OUT/'notion_poc_links.csv',link_rows)
    incidents=[{'poc_key':p,'target_count':len(ids),'projects':sorted({selected[i]['metadata']['project'] for i in ids}),'sample_ids':ids} for p,ids in sorted(incident_ids.items())]
    table(OUT/'incident_target_groups.csv',incidents)
    issue_guide={
        'NO_RETAINED_NOTION_CONTENT':('P1','Chưa có nội dung Notion gắn với mẫu','Tìm đúng trang theo vụ, ngày và PoC; nếu không có thì ghi PoC-only, không tự tạo mô tả Notion.'),
        'NOTION_DOES_NOT_IDENTIFY_A_SPECIFIC_LINE_OR_FUNCTION_IN_RETAINED_CONTENT':('P1','Text Notion chưa chỉ rõ dòng/hàm','Đọc ảnh code hoặc bổ sung bằng chứng gốc; giữ mức mô tả chung nếu chưa xác định được.'),
        'NO_GITHUB_POC_LINK_IN_RETAINED_NOTION':('P1','Notion chưa chứa link GitHub PoC','Ghi PoC đã xác minh từ GitHub thành nguồn bổ sung; không nói link này có sẵn trên Notion.'),
        'NOTION_POC_REFERENCE_NOT_RESOLVED_TO_SELECTED_TEST':('P1','Link Notion và file PoC cần đối chiếu','Đối chiếu ngày/tên/địa chỉ trong PoC; giữ cả link gốc, link canonical và lý do sửa.'),
        'NOTION_LOCATION_MAPPING_NEEDS_REVIEW':('P0','Vị trí Notion chưa map vào đúng source đích','Kiểm tra target, proxy/implementation, owner của hàm và raw file; không chọn dòng gần giống để ép khớp.'),
        'SOME_EXPLICIT_MARKERS_AMBIGUOUS_OR_UNMATCHED':('P1','Một số fragment/marker chưa map duy nhất','Giữ các mapping chắc chắn; ghi fragment mơ hồ riêng và không tự gán thêm dòng.'),
        'ANNOTATION_MATCHES_OTHER_CONTRACT_OR_LIBRARY_WITHOUT_RETAINED_RELATION':('P0','Đoạn code nằm ở owner khác','Cần chứng minh library/module/implementation thực thi tại vụ hack, hoặc chọn lại target.'),
        'KNOWN_WRONG_PATCHED_OR_PROXY_ONLY_TARGET':('P0','Hồ sơ cũ đã ghi sai target, source đã vá hoặc chỉ có proxy stub','Giữ nguồn cũ để đối chiếu; tìm đúng source vulnerable và block lịch sử trước khi tạo nhãn mới.'),
        'TARGET_BINDING_OR_COMPONENT_SCOPE_INCOMPLETE':('P0','Thiếu binding hoặc component liên quan','Bổ sung quan hệ địa chỉ tại block PoC và source của component thực sự chứa lỗi.'),
        'MULTI_CONTRACT_COMPONENTS_AND_CALL_EDGES_MUST_BE_RETAINED':('P1','Cần bộ source và quan hệ gọi của nhiều contract','Liệt kê component/địa chỉ/source/role và root-to-sink call edges; một file flatten chưa chứng minh đủ cả vụ.'),
        'SOURCE_HASH_MISMATCH':('P0','Source không khớp hash','Dừng dùng mapping cũ và đối chiếu snapshot gốc.'),
        'POC_HASH_OR_GIT_BLOB_MISMATCH':('P0','PoC không khớp snapshot','Đối chiếu đúng Git blob trước khi sử dụng anchor.'),
        'STORED_MAPPING_INTEGRITY_FAILURE':('P0','Mapping cũ không khớp block/raw/flat text','Rà lại nguồn và số dòng, không tái sử dụng kết luận cũ.'),
        'NO_VERIFIED_SOURCE_PACKAGE_RECONSTRUCTED':('P0','Chưa khôi phục được package source verified','Bổ sung source verified và metadata compiler.'),
    }
    work=[]
    for c in cases:
        for code in c['missing_or_review_items']:
            priority,title,action=issue_guide[code]
            work.append({'Ưu tiên':priority,'Dự án':c['project'],'ID':c['sample_id'],'Mã':code,'Vấn đề':title,'Việc cần làm':action,'Notion':c['notion_url'],'PoC':c['poc_immutable_url'],'Source':c['source_explorer_url']})
        if c['notion_image_block_count']:
            work.append({'Ưu tiên':'P1' if c['notion_location_level']=='unspecified' else 'P2','Dự án':c['project'],'ID':c['sample_id'],
                         'Mã':'NOTION_IMAGES_NOT_INSPECTED','Vấn đề':f'{c["notion_image_block_count"]} ảnh Notion chưa được đọc',
                         'Việc cần làm':'Khôi phục ảnh gốc và đối chiếu code trong ảnh; không suy rằng Notion không chỉ dòng chỉ vì snapshot text không có code.',
                         'Notion':c['notion_url'],'PoC':c['poc_immutable_url'],'Source':c['source_explorer_url']})
    table(OUT/'work_items.csv',work)

    from openpyxl import Workbook
    from openpyxl.styles import Alignment,Font,PatternFill
    wb=Workbook();ws=wb.active;ws.title='Read_first'
    notes=[
        ['Phạm vi','265 ID thuộc bundles 01–03; không sửa source/GT.'],
        ['Bằng chứng','Snapshot Notion/PoC/source đã lưu; chưa kiểm tra trang web hiện tại.'],
        ['Notion chỉ hàm','Được giữ là bằng chứng ở cấp hàm; không tự biến thành annotation câu lệnh.'],
        ['Source nhiều file','Khác với lỗi nhiều contract. Xem source_layout, architecture và logic_scope riêng.'],
        ['Logic scope','Đọc cùng logic_scope_reason/origin. Giá trị chưa xác định là phần cần bổ sung, không gán nhãn single mặc định.'],
        ['Mapping','Token match duy nhất và mapping ngoại lệ đã review được ghi riêng; xem Notion_mappings.'],
        ['PoC links','Có URL GitHub chưa chắc trỏ đúng file hiện tại. Phân biệt direct/relocated/README anchor/unresolved trong PoC_links.'],
        ['Target nhiều contract','Các ID dùng chung PoC giữ nguyên trong Incident_targets; không tự loại secondary targets vì cùng một vụ.'],
        ['Giới hạn','Đủ chuỗi bằng chứng văn bản không đồng nghĩa exploit đã chạy, target bytecode equality hay category đã được người dùng duyệt.'],
    ]
    ws.append(['Mục','Giải thích'])
    for row in notes:ws.append(row)
    for k,v in summary.items():
        if k not in {'rules'}:
            ws.append([k,json.dumps(v,ensure_ascii=False) if isinstance(v,(dict,list)) else v])
    def sheet(name,rows):
        s=wb.create_sheet(name)
        if not rows:return
        fields=list(dict.fromkeys(k for r in rows for k in r));s.append(fields)
        for r in rows:
            vals=[]
            for k in fields:
                v=r.get(k)
                if isinstance(v,(dict,list)):v=json.dumps(v,ensure_ascii=False)
                vals.append(v[:32760] if isinstance(v,str) else v)
            s.append(vals)
    labels={'statement':'Chỉ câu lệnh','function':'Chỉ hàm','statement_and_function':'Cả câu lệnh và hàm','unspecified':'Chưa chỉ rõ trong text đã lưu','numeric_explorer_reference':'Có link số dòng; cần resolve file','function_selector_reference':'Có selector hàm; cần resolve ABI'}
    overview=[]
    for c in cases:
        overview.append({
            'STT':c['number'],'Dự án':c['project'],'ID':c['sample_id'],'Bộ':c['bucket'],
            'Thuộc final33':c['in_final33'],'Có nội dung Notion đã lưu':c['notion_snapshot_present'],
            'Notion chỉ vị trí ở mức':labels[c['notion_location_level']],'Tên hàm trên Notion':c['notion_function_names'],
            'URL Notion':c['notion_url'],'URL PoC hiện có':c['poc_immutable_url'],
            'PoC được Notion liên kết':bool(c['notion_github_poc_links']),'Đối chiếu link Notion-PoC':c['notion_poc_link_resolved_in_cached_evidence'],
            'PoC hiện tồn tại và cùng hash':c['poc_path_exists_at_live_commit'] and c['poc_live_blob_equals_saved'],
            'Source có và đúng hash':c['source_hash_integrity'],'URL source':c['source_explorer_url'],
            'Tên contract source':c['source_contract_name'],'Số file source verified':c['verified_source_file_count'],
            'Source single/multi file':c['source_layout'],'Số định nghĩa contract':c['contract_definition_count'],
            'Kiến trúc triển khai':c['architecture'],'Phạm vi logic lỗi':c['logic_scope'],
            'Lý do phân loại scope':c['logic_scope_reason'],'Số target cùng PoC':c['same_poc_target_count'],
            'Kết quả mapping':c['mapping_status'],'Dòng flatten map được':c['mapped_flatten_lines'],
            'Hàm source map được':c['matched_notion_functions'],'Số ảnh Notion chưa đọc':c['notion_image_block_count'],
            'Vấn đề cần xử lý':c['missing_or_review_items'],'Ghi chú bằng chứng cũ':c['prior_review_evidence_gap'],
        })
    sheet('Checklist_265',overview)
    sheet('Viec_can_lam',work)
    sheet('Cases_265',compact);sheet('Notion_mappings',mapping_rows);sheet('Function_mappings',function_rows);sheet('PoC_links',link_rows)
    sheet('Source_definitions',definition_rows);sheet('Incident_targets',incidents)
    for s in wb:
        s.freeze_panes='C2';s.auto_filter.ref=s.dimensions
        for cell in s[1]:cell.font=Font(bold=True,color='FFFFFF');cell.fill=PatternFill('solid',fgColor='245A73');cell.alignment=Alignment(wrap_text=True)
        s.row_dimensions[1].height=42
        for col in s.columns:
            header=str(col[0].value or '')
            width=28 if header in {'project','logic_scope','architecture','mapping_status'} else 56 if any(t in header for t in ['url','reason','gap','path','root_cause','items','explanation']) else 24
            s.column_dimensions[col[0].column_letter].width=width
        for row in s.iter_rows(min_row=2):
            for cell in row:
                cell.alignment=Alignment(vertical='top',wrap_text=True)
                if isinstance(cell.value,str) and cell.value.startswith('https://') and '\n' not in cell.value:
                    cell.hyperlink=cell.value;cell.font=Font(color='0563C1',underline='single')
    wb.save(OUT/'evidence_chain_265.xlsx')
    import shutil
    (OUT/'build_audit.py').write_text('from pathlib import Path\nimport runpy\nrunpy.run_path(str(Path(__file__).resolve().parents[2] / "_tools/audit_evidence_chain.py"), run_name="__main__")\n',encoding='utf-8')
    (OUT/'github_poc_tree_snapshot.json').write_bytes(encoded(live_tree))
    (OUT/'offline_auxiliary.json.gz').write_bytes(gzip.compress(encoded({'github_tree':tree,'github_readme_sections':readmes,'live_github_tree':live_tree,'notion_collection_rows':collection_rows}),mtime=0))
    after={p:sha((ROOT/p).read_bytes()) for p in protected}
    assert after==protected,'Protected sources/GT/manifests changed'
    assert len(cases)==265 and len({c['sample_id'] for c in cases})==265
    assert sum(c['in_final33'] for c in cases)==33 and sum(c['in_pr2_proposal36'] for c in cases)==36
    receipt={'protected_inputs_checked':len(protected),'protected_changes':[],'report_hashes':{p.name:sha(p.read_bytes()) for p in OUT.iterdir() if p.is_file() and p.name!='verification.json'},'checks':'265 unique IDs; all source/PoC hashes recomputed; original55 marker block/raw/flat texts checked; protected inputs unchanged'}
    (OUT/'verification.json').write_bytes(encoded(receipt))
    return summary


def verify_receipt(directory):
    receipt = json.loads((directory / 'verification.json').read_text())
    for name, digest in receipt['report_hashes'].items():
        if hashlib.sha256((directory / name).read_bytes()).hexdigest() != digest:
            raise ValueError('Audit artifact hash mismatch: ' + name)


def main():
    import argparse
    import tempfile
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--out', type=Path)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    root = args.root.resolve()
    out = args.out or root / 'report/evidence_chain_2026-12-09'
    if args.check:
        verify_receipt(out)
        with tempfile.TemporaryDirectory(prefix='defi-evidence-check-') as temporary:
            stage = Path(temporary)
            summary = build(root, stage)
            for path in stage.iterdir():
                if path.name in {'verification.json', 'evidence_chain_265.xlsx'}:
                    continue
                if not (out/path.name).is_file() or (out/path.name).read_bytes()!=path.read_bytes():
                    raise ValueError('Stale audit output: '+path.name)
            from openpyxl import load_workbook
            a=load_workbook(out/'evidence_chain_265.xlsx',read_only=True,data_only=True)
            b=load_workbook(stage/'evidence_chain_265.xlsx',read_only=True,data_only=True)
            try:
                if a.sheetnames!=b.sheetnames or any(list(a[n].values)!=list(b[n].values) for n in a.sheetnames):
                    raise ValueError('Stale audit workbook values')
            finally:
                a.close();b.close()
    else:
        summary = build(root, out)
    print(json.dumps({'result':'passed' if args.check else 'written',**summary},ensure_ascii=False))


if __name__=='__main__':
    main()
