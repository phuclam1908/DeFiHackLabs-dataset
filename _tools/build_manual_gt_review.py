"""Package the 265 individual static-review decisions, without adjudicating them.

The reviewer-authored decisions are inputs. This exporter only resolves exact
source/PoC evidence and function spans, checks coverage, and renders review files.
It never runs Solidity, a PoC, a compiler or RPC, and never changes existing GT.
"""
import argparse
from collections import Counter
import csv
import gzip
import hashlib
import io
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from solidity_locations import function_at, parse, raw_location

BASE = Path('report/manual_gt_2026-12-09')
AUDIT = Path('report/evidence_chain_2026-12-09/audit.json')
PRIOR = Path('report/notion_taxonomy_2026-12-06/review.json')
SNAP = Path('report/evidence_expansion_2026-12-06/inputs.json.gz')


def load(path):
    b = path.read_bytes()
    return json.loads(gzip.decompress(b) if path.suffix == '.gz' else b)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def encoded(v):
    return (json.dumps(v, ensure_ascii=False, indent=2) + '\n').encode()


def safe_cell(v):
    if isinstance(v, (dict, list)):
        v = json.dumps(v, ensure_ascii=False)
    if isinstance(v, str) and v.startswith(('=', '+', '-', '@')):
        return "'" + v
    return v


def csv_bytes(rows):
    buf = io.StringIO(newline='')
    writer = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows({k: safe_cell(v) for k, v in r.items()} for r in rows)
    return b'\xef\xbb\xbf' + buf.getvalue().encode()


def workbook_bytes(sheets):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    wb = Workbook()
    wb.remove(wb.active)
    for name, rows in sheets:
        ws = wb.create_sheet(name)
        if not rows:
            continue
        fields = list(rows[0])
        ws.append(fields)
        for r in rows:
            ws.append([safe_cell(r.get(k)) for k in fields])
        for cell in ws[1]:
            cell.font = Font(bold=True, color='FFFFFF')
            cell.fill = PatternFill('solid', fgColor='244062')
        ws.freeze_panes = 'A2'
        ws.auto_filter.ref = ws.dimensions
        for cells in ws.columns:
            col = cells[0].column_letter
            ws.column_dimensions[col].width = min(80, max(14, max(len(str(c.value or '')) for c in cells[:50]) + 2))
        for row in ws.iter_rows(min_row=2):
            for c in row:
                c.alignment = Alignment(vertical='top', wrap_text=True)
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def build(root):
    root = Path(root).resolve()
    decisions = load(root/BASE/'decisions.json')
    for p, h in decisions['locked_inputs_sha256'].items():
        if sha((root/p).read_bytes()) != h:
            raise ValueError('Reviewed evidence changed: ' + p)
    audit = load(root/AUDIT)['cases']
    prior = {r['sample_id']: r for r in load(root/PRIOR)['cases']}
    snapshots = load(root/SNAP)
    canonical = load(root/'dataset_v2/dataset.json')
    contracts = {c['sample_id']: c for c in canonical['contracts']}
    old_findings = {}
    for f in canonical['findings']:
        old_findings.setdefault(f['contract_id'], []).append(f)
    records = decisions['records']
    if [r['n'] for r in records] != list(range(1, 266)) or len(audit) != 265:
        raise ValueError('Require exactly one ordered manual decision for every ID')
    categories = set(load(root/'dataset_v2/policy.json')['categories'])
    outcomes = []; gt = []; table = []; parsed_cache = {}
    for r in records:
        a = audit[r['n']-1]; p = prior[a['sample_id']]; c = contracts[a['sample_id']]
        path = root/a['source_path']; raw = path.read_bytes()
        if sha(raw) != a['source_sha256']:
            raise ValueError('Source hash changed: ' + a['sample_id'])
        text = raw.decode(); lines = text.splitlines()
        key = a['source_sha256']
        if key not in parsed_cache:
            parsed_cache[key] = parse(text)
        parsed = parsed_cache[key]
        poc = snapshots['pocs'][a['poc_key']]['text']
        if sha(poc.encode()) != a['poc_sha256']:
            raise ValueError('PoC hash changed: ' + a['sample_id'])
        poc_lines = poc.splitlines()
        source_evidence = []
        for n in sorted(set(r['source_lines'])):
            if type(n) is not int or not 1 <= n <= len(lines):
                raise ValueError('Invalid reviewed source location')
            source_evidence.append({'line': n, 'text': lines[n-1]})
        if any(type(n) is not int or not 1 <= n <= len(poc_lines) for n in r['poc_lines']):
            raise ValueError('Invalid reviewed PoC location: ' + a['sample_id'])
        eligible = r['eligibility'].startswith('static_ready')
        category = r.get('category') or p['notion_category']
        if eligible:
            if not all([a['notion_snapshot_present'], a['saved_compile_passed'],
                        a['source_hash_integrity'], a['poc_live_blob_equals_saved']]):
                raise ValueError('Eligible record lacks required retained evidence')
            if a['notion_location_level'] == 'unspecified' or a['poc_source_binding_scope'].startswith('unresolved'):
                raise ValueError('Eligible record lacks an explicit mapped description or binding')
            if category not in categories:
                raise ValueError('Unknown category')
        reviewed_locations = []
        for n in r.get('gt_evidence_lines', []):
            if not 1 <= n <= len(lines):
                raise ValueError('Invalid GT evidence line')
            fn = function_at(parsed, n)
            if fn is None:
                raise ValueError(f'GT locator outside function/modifier: {a["project"]}:{n}')
            if not any(x['function'] == fn for x in reviewed_locations):
                reviewed_locations.append({'level': 'function' if fn['kind'] != 'modifier' else 'modifier',
                    'path': a['source_path'], 'source_sha256': a['source_sha256'], 'function': fn,
                    'representative_evidence_lines': [], 'original_source': raw_location(parsed, fn['start_line'], a['verified_source_files'])})
            target = next(x for x in reviewed_locations if x['function'] == fn)
            target['representative_evidence_lines'].append(n)
        if eligible and not reviewed_locations:
            raise ValueError('A supported GT needs an explicit reviewed function')
        local_category_corrected = bool(category and category != p['notion_category'])
        outcome = {**r, 'sample_id': a['sample_id'], 'project': a['project'],
            'contract_id': c['contract_id'], 'case_id': c['case_ids'][0],
            'static_dataset_eligible': eligible, 'source_claim_verdict': r['verdict'],
            'verdict_scope': 'stored_source_claim_under_recorded_preconditions; not runtime reproduction',
            'source_path': a['source_path'], 'source_sha256': a['source_sha256'],
            'chain': a['chain'], 'id_address': a['id_address'], 'source_address': a['source_address'],
            'notion_url': a['notion_url'], 'notion_location_level': a['notion_location_level'],
            'notion_to_poc_status_before_manual_review': a['notion_poc_link_resolved_in_cached_evidence'],
            'source_binding_scope': a['poc_source_binding_scope'], 'saved_compile_passed': a['saved_compile_passed'],
            'source_layout': a['source_layout'], 'deployment_architecture': a['architecture'],
            'logic_scope_before_manual_review': a['logic_scope'],
            'prior_disposition': a['current_pr4_disposition'], 'in_final33': a['in_final33'],
            'prior_category': p['notion_category'], 'reviewed_category': category,
            'category_corrected': local_category_corrected,
            'source_evidence': source_evidence,
            'poc': {'path': a['poc_key'], 'sha256': a['poc_sha256'], 'url': a['poc_immutable_url'],
                'reviewed_lines': r['poc_lines'], 'snapshot_path': str(SNAP),
                'snapshot_json_pointer': '/pocs/' + a['poc_key'].replace('~','~0').replace('/','~1') + '/text'},
            'audit_evidence': {'path': str(AUDIT), 'json_pointer': f'/cases/{r["n"]-1}'},
            'prior_finding_ids': [f['finding_id'] for f in old_findings.get(c['contract_id'], [])],
            'reviewed_locations': reviewed_locations,
            'independent_review_completed': False, 'human_approved': False, 'runtime_replayed': False,
            'canonical_approval_receipt_created': False, 'negative_label': None}
        outcomes.append(outcome)
        row = {'number':r['n'], 'project':a['project'], 'sample_id':a['sample_id'],
            'static_dataset_eligible':eligible, 'decision':r['eligibility'],
            'code_claim_verdict':r['verdict'], 'reviewed_category':category or '',
            'prior_category':p['notion_category'] or '', 'source_path':a['source_path'],
            'source_sha256':a['source_sha256'], 'source_lines':r['source_lines'],
            'gt_evidence_lines':r.get('gt_evidence_lines',[]), 'notion_url':a['notion_url'] or '',
            'poc_url':a['poc_immutable_url'], 'poc_lines':r['poc_lines'],
            'source_layout':a['source_layout'], 'logic_scope':a['logic_scope'],
            'in_final33':a['in_final33'], 'prior_disposition':a['current_pr4_disposition'],
            'reason':r['reason'], 'preconditions':r['preconditions'],
            'independent_review_completed':False, 'runtime_replayed':False}
        table.append(row)
        if eligible:
            gt.append({'review_id':f'manual-gt-{r["n"]:03}', 'sample_id':a['sample_id'],
                'contract_id':c['contract_id'], 'case_id':c['case_ids'][0], 'project':a['project'],
                'chain':a['chain'],'id_address':a['id_address'],'source_address':a['source_address'],
                'source':c['source'],'compiler':c['compiler'],'saved_compile':c['saved_compile'],
                'notion':{'url':a['notion_url'],'location_level':a['notion_location_level'],
                    'audit_path':str(AUDIT),'audit_json_pointer':f'/cases/{r["n"]-1}'},
                'poc':outcome['poc'],
                'category':category, 'category_profile':decisions['profile'],
                'status':'single_reviewer_static_supported', 'reason':r['reason'],
                'preconditions':r['preconditions'], 'case_kind':r.get('case_kind','reported_incident_poc'),
                'scope':'identified_claim_only_not_exhaustive_contract_safety',
                'locations':reviewed_locations, 'review_evidence':{'path':str(BASE/'review.json'), 'json_pointer':f'/cases/{r["n"]-1}'},
                'claims_explicitly_split':r['n'] in {65,231},
                'mechanisms':(['stale_coar_reward_clock','manipulable_pair_balance_valuation'] if r['n']==65 else
                              ['reverting_push_refund','refund_progress_bid_count_mismatch'] if r['n']==231 else []),
                'independent_review_completed':False,'canonical_status':'proposed','runtime_replayed':False})
            current=gt[-1]
            def claim(suffix, category_, reason_, evidence_lines):
                locs=[]
                for loc in reviewed_locations:
                    selected=sorted(set(loc['representative_evidence_lines']) & set(evidence_lines))
                    if selected:locs.append({**loc,'representative_evidence_lines':selected})
                if not locs:raise ValueError('A split finding has no reviewed location')
                return {'finding_id':current['review_id']+'-'+suffix,'category':category_,
                    'root_cause':reason_,'preconditions':r['preconditions'],'locations':locs,
                    'review_status':'single_reviewer_static_supported','independent_review_completed':False}
            if r['n']==65:
                current['findings']=[claim('reward-clock','business_logic_flaw',
                    'A claim paid from coar-derived accrual updates only wtoRewardTime, leaving the contributing coarRewardTime stale.',[422,466]),
                    claim('spot-valuation','price_manipulation',
                    'LP reward valuation reads donated current pair token balance as the price/value basis.',[482])]
            elif r['n']==231:
                current['findings']=[claim('push-refund','dos',
                    'A rejecting bidder can revert the entire sequential push-refund transaction.',[602,603]),
                    claim('counter-lock','dos',
                    'Project withdrawal compares refund progress counted by bids against total auction units, preventing completion for multi-unit bids.',[617])]
            else:
                current['findings']=[claim('primary',category,r['reason'],r['gt_evidence_lines'])]
    ready = [x for x in table if x['static_dataset_eligible']]
    held = [x for x in table if not x['static_dataset_eligible']]
    summary = {'total_ids':265,'static_supported_dataset_ids':len(ready),'not_ready_ids':len(held),
        'source_claim_verdicts':dict(sorted(Counter(x['source_claim_verdict'] for x in outcomes).items())),
        'claim_supported_but_dataset_incomplete':sum(x['source_claim_verdict']=='confirmed' and not x['static_dataset_eligible'] for x in outcomes),
        'original_final33_members':sum(x['in_final33'] for x in outcomes),
        'original_final33_static_ready':sum(x['in_final33'] for x in ready),
        'original_final33_not_ready':sum(x['in_final33'] for x in held),
        'prior_proposed160_static_ready':sum(x['prior_disposition']=='proposed' for x in ready),
        'rescued_from_nonproposed':sum(x['prior_disposition']!='proposed' for x in ready),
        'prior_proposed160_not_ready':sum(x['prior_disposition']=='proposed' for x in held),
        'reviewed_category_changes':sum(x['category_corrected'] for x in outcomes if x['static_dataset_eligible']),
        'supported_poc_groups':len({x['case_id'] for x in outcomes if x['static_dataset_eligible']}),
        'function_or_modifier_gt_entries':sum(len(x['locations']) for x in gt),
        'reviewed_findings':sum(len(x['findings']) for x in gt),
        'formal_v2_confirmation_receipts_added':0,'human_or_independent_approvals_added':0,
        'new_compilations':0,'new_exploit_replays':0,'new_rpc_requests':0}
    if summary['static_supported_dataset_ids'] != 114 or summary['original_final33_static_ready'] != 28:
        raise ValueError('Manual decision count changed; review the report narrative before release')
    method = {'reviewer':decisions['reviewer'],'reviewed_at_utc':decisions['reviewed_at_utc'],
        'source_revision':decisions['reviewed_git_commit'],'github_evidence_revision':decisions['reviewed_github_commit'],
        'profile':decisions['profile'],'verdict_scope':'claim-oriented static review of all265 IDs, not exhaustive audits or runtime verification',
        'decision_origin':'Each decision was authored inline after reading claim-specific source/guards and retained PoC/Notion evidence. Existing dispositions were not converted automatically into verdicts.',
        'decisive_gap_policy':'A missing required artifact can settle dataset-ineligible status without claiming the rest of that contract was exhaustively audited.',
        'evidence_level':'Saved public Notion/PoC/source snapshots and retained historical bindings; no live Notion/RPC/bytecode revalidation.',
        'ready_definition':['retained Notion with explicit source-function/statement claim locator',
            'GitHub PoC linked/resolved, including the explicit DPC anchor-date correction',
            'exact source/hash and retained exact-source compile pass',
            'reviewed source/PoC target relation under recorded binding scope',
            'source controls, affected functions, mechanism/category and preconditions stated',
            'single-target root or explicitly assembled static multi-component case'],
        'limitations':['One Codex reviewer; no human/independent signature.',
            'Static support is conditional on reported fork state and supplied fixture preconditions.',
            'Notion text/code snapshots were read; image contents were not inspected. Existing image gaps remain in the evidence-chain audit.',
            'LQDX is an alert/demo fixture with synthetic victim approval; it is not presented as a proven historical drain.',
            'Function-level GT is emitted; representative source lines are evidence, not automatically statement labels.',
            'No safe/negative labels; prior sources, final33 and GT exports remain unchanged.']}
    review_bytes=encoded({'schema_version':1,'summary':summary,'method':method,'cases':outcomes})
    for item in gt:item['review_evidence']['sha256']=sha(review_bytes)
    outputs = {BASE/'review.json':review_bytes,
        BASE/'summary.json':encoded(summary),BASE/'cases_265.csv':csv_bytes(table),
        BASE/'ready_114.csv':csv_bytes(ready),BASE/'not_ready_151.csv':csv_bytes(held),
        BASE/'reviewed_function_gt.json':encoded({'schema_version':1,'profile':decisions['profile'],
            'path_base':'repository_root','status':'single_reviewer_static_supported','contracts':gt}),
        }
    thb=[x for x in outcomes if x['n'] in {69,92}]
    outputs[BASE/'component_cases.json']=encoded({'schema_version':1,
        'status':'single_reviewer_static_supported_not_independent_approval',
        'cases':[{'case_id':thb[0]['case_id'],'project':'Thunder Brawl',
            'nodes':[{'sample_id':x['sample_id'],'contract_id':x['contract_id'],'chain':x['chain'],
                'address':x['source_address'],'source_path':x['source_path'],'source_sha256':x['source_sha256'],
                'role':'reward_nft' if x['n']==69 else 'house_wallet'} for x in thb],
            'edges':[{'from':'house_wallet','to':'reward_nft','evidence':'House_Wallet.sol sendReward241-242, called before winners deletion267'},
                {'from':'reward_nft','to':'attacker_receiver_fixture','evidence':'THB_Roulette.sol _safeMint1538 invokes ERC721 receiver'},
                {'from':'attacker_receiver_fixture','to':'house_wallet','evidence':'THB_exp.sol onERC721Received78-88 calls claimReward86'}],
            'receiver_fixture':{'snapshot_path':str(SNAP),'poc_path':thb[0]['poc']['path'],
                'sha256':thb[0]['poc']['sha256'],'lines':[78,84,85,86,88]},
            'independent_review_completed':False,'runtime_edges_replayed':False,
            'binding_scope':'Direct protocol address literals in the retained PoC and exact explorer-source snapshots; not runtime bytecode equality.'}]})
    corrections = [x for x in outcomes if x['static_dataset_eligible'] and (x['category_corrected'] or x['eligibility']!='static_ready')]
    outputs[BASE/'review_265.xlsx'] = workbook_bytes([
        ('Read_first',[{'item':k,'value':v} for k,v in summary.items()]),
        ('All_265',table),('Ready_114',ready),('Not_ready_151',held),
        ('Corrections',[{'number':x['n'],'project':x['project'],'prior_category':x['prior_category'],
            'reviewed_category':x['reviewed_category'],'reason':x['reason']} for x in corrections])])
    catalog = ['# Manual static review — 265 IDs','',
        'Ready means one-reviewer static evidence completeness; it is not a formal v2 approval or runtime result.',
        '', '| # | Project | ID | Dataset | Code claim | Category | Decision and proof gap |',
        '|---:|---|---|---|---|---|---|']
    for x in outcomes:
        note=x['reason'].replace('|','\\|').replace('\n',' ')
        catalog.append(f'| {x["n"]} | {x["project"]} | `{x["sample_id"]}` | {"ready" if x["static_dataset_eligible"] else "hold"} | {x["source_claim_verdict"]} | {x["reviewed_category"] or "pending"} | {note} |')
    outputs[BASE/'CATALOG.md']=('\n'.join(catalog)+'\n').encode()
    hashes={str(p):sha(b) for p,b in outputs.items()}
    inputs={**decisions['locked_inputs_sha256'],str(BASE/'decisions.json'):sha((root/BASE/'decisions.json').read_bytes()),
            '_tools/build_manual_gt_review.py':sha(Path(__file__).read_bytes())}
    outputs[BASE/'manifest.json']=encoded({'schema_version':1,'summary':summary,'inputs_sha256':inputs,
        'outputs_sha256':hashes,'all_source_hashes_verified':265,'all_poc_hashes_verified':265,
        'approval_receipts_modified':False,'original_final33_modified':False,'sources_modified':False})
    return outputs,summary


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1])
    ap.add_argument('--check',action='store_true')
    args=ap.parse_args(); outputs,summary=build(args.root)
    if args.check:
        from openpyxl import load_workbook
        for p,b in outputs.items():
            saved=(args.root/p).read_bytes()
            if p.suffix=='.xlsx':
                a=load_workbook(io.BytesIO(saved),read_only=True,data_only=False)
                c=load_workbook(io.BytesIO(b),read_only=True,data_only=False)
                if a.sheetnames!=c.sheetnames or any(list(a[s].values)!=list(c[s].values) for s in a.sheetnames):
                    raise ValueError('Workbook changed: '+str(p))
            elif p.name=='manifest.json':
                # XLSX container timestamps can differ; its saved hash is verified separately.
                want=json.loads(b); got=json.loads(saved)
                key=str(BASE/'review_265.xlsx')
                want['outputs_sha256'][key]=got['outputs_sha256'][key]
                if want!=got:raise ValueError('Manifest mismatch')
                for rel,h in got['outputs_sha256'].items():
                    if sha((args.root/rel).read_bytes())!=h:raise ValueError('Saved artifact hash mismatch: '+rel)
            elif saved!=b:raise ValueError('Generated output changed: '+str(p))
    else:
        for p,b in outputs.items():
            out=args.root/p;out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(b)
    print(json.dumps({'result':'passed','check_only':args.check,**summary},ensure_ascii=False))


if __name__=='__main__':
    main()
