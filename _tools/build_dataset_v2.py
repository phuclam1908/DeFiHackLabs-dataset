"""Build/verify the versioned incident dataset and proposed GT views offline.

The original final33, SmartBugs snapshots, Solidity files and bundle manifests
are inputs. This module never promotes labels or executes a compiler/exploit.
"""
import argparse
from collections import Counter, defaultdict
import copy
import csv
import gzip
import hashlib
import io
import json
import os
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from solidity_locations import function_at, parse, raw_location

BASE = Path('dataset_v2')
AUDIT = Path('report/evidence_chain_2026-12-09')
REVIEW = Path('report/notion_taxonomy_2026-12-06/review.json')
SNAPSHOT = Path('report/evidence_expansion_2026-12-06/inputs.json.gz')
POLICY = BASE / 'policy.json'
CURATION = BASE / 'curation.json'
RECEIPTS = BASE / 'review_decisions.json'
SCHEMA = BASE / 'schema.json'
ROLES = {'root', 'sink', 'context'}


def load(path):
    raw = path.read_bytes()
    return json.loads(gzip.decompress(raw) if path.suffix == '.gz' else raw)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def inside(root, relative):
    require(isinstance(relative, str) and not Path(relative).is_absolute(), 'Expected relative source path')
    path = (root / relative).resolve()
    require(path.is_relative_to(root.resolve()), 'Path escapes repository: ' + relative)
    return path


def pointer(document, value):
    if value == '':
        return document
    require(value.startswith('/'), 'Invalid JSON pointer')
    for part in value[1:].split('/'):
        part = part.replace('~1', '/').replace('~0', '~')
        document = document[int(part)] if isinstance(document, list) else document[part]
    return document


def escape(part):
    return str(part).replace('~', '~0').replace('/', '~1')


def label_hash(finding):
    keys = ['case_id', 'contract_id', 'context_sha256', 'category', 'root_cause', 'preconditions',
            'preconditions_status', 'counterevidence', 'call_path', 'locations', 'evidence_ids', 'coverage_scope', 'claim_granularity']
    return digest(canonical({key: finding[key] for key in keys}))


def context_hash(case, contract, policy):
    return digest(canonical({'case':case,'contract':contract,'policy':policy}))


def require_review(record, checks):
    require(record.get('reviewer') and record.get('independent_reviewer') and
            record['reviewer']!=record['independent_reviewer'], 'Record independent case/component reviewers')
    require(record.get('evidence_notes') and all(record.get('checks',{}).get(k) is True for k in checks), 'Incomplete case/component review')


def manual_locations(contract, parsed, locations):
    result=[]
    for loc in locations:
        n=loc['line']
        require(type(n) is int and 1<=n<=len(parsed['lines']),'Invalid manual location line')
        fn=function_at(parsed,n)
        if loc['level']=='function':
            matches=[function_at(parsed,parsed['tokens'][x['end']][1]) for x in parsed['functions'] if x['line']==n]
            require(len(matches)==1,'Manual function line is ambiguous or absent')
            fn=matches[0];start,end=fn['start_line'],fn['end_line']
        else:start=end=n
        result.append({'level':loc['level'],'path':contract['source']['path'],'source_sha256':contract['source']['sha256'],
                       'start_line':start,'end_line':end,'code':parsed['lines'][start-1],
                       'roles':loc['roles'],'scored':loc.get('scored',True),'function':fn,
                       'original_source':raw_location(parsed,start,contract['source']['verified_file_names']),
                       'origin':'manual_curation_proposal','notion_support':'manual_review_not_fabricated_notion_annotation'})
    return result


def csv_bytes(rows):
    buf = io.StringIO(newline='')
    if rows:
        fields = list(dict.fromkeys(k for row in rows for k in row))
        writer = csv.DictWriter(buf, fieldnames=fields, lineterminator='\n')
        writer.writeheader()
        for row in rows:
            writer.writerow({k: json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else v
                             for k, v in row.items()})
    return b'\xef\xbb\xbf' + buf.getvalue().encode()


def export_statements(findings, contracts, root, *, roots_only=False, confirmed=False):
    by_contract = defaultdict(lambda: defaultdict(set))
    for f in findings:
        if f['review_status']=='held':continue
        if confirmed and f['review_status'] != 'confirmed':
            continue
        for loc in f['locations']:
            if loc['level'] != 'statement' or not loc['scored']:
                continue
            if roots_only and 'root' not in loc['roles']:
                continue
            by_contract[f['contract_id']][f['category']].update(range(loc['start_line'], loc['end_line'] + 1))
    exported = []
    for cid, labels in sorted(by_contract.items()):
        c = contracts[cid]
        relative = os.path.relpath(root/c['source']['path'], root/BASE/'views').replace(os.sep, '/')
        exported.append({'name': c['source']['original_filename'], 'path': relative,
                         'pragma': c['compiler']['version'], 'source': c['source']['explorer_url'],
                         'vulnerabilities': [{'category': category, 'lines': sorted(lines)}
                                             for category, lines in sorted(labels.items())]})
    return exported


def export_functions(findings, contracts, *, confirmed=False):
    rows = []
    for f in findings:
        if f['review_status']=='held':continue
        if confirmed and f['review_status'] != 'confirmed':
            continue
        seen = set()
        for loc in f['locations']:
            fn = loc.get('function')
            if not loc['scored'] or fn is None or fn.get('kind')=='modifier':
                continue
            key = (fn['contract'], fn['signature'], fn['start_line'], fn['end_line'])
            if key in seen:
                continue
            seen.add(key)
            rows.append({'finding_id': f['finding_id'], 'case_id': f['case_id'], 'contract_id': f['contract_id'],
                         'sample_id': contracts[f['contract_id']]['sample_id'], 'category': f['category'],
                         'path': loc['path'], 'source_sha256': loc['source_sha256'], 'function': fn,
                         'label_origin': 'reviewed_source_location_proposal', 'review_status': f['review_status'],
                         'notion_support': loc['notion_support'], 'label_sha256': f['label_sha256']})
    return rows


def validate_dataset(root, data, policy):
    """Check identities, source/label binding, evidence and approval invariants."""
    root = Path(root).resolve()
    cases = {x['case_id']: x for x in data['cases']}
    contracts = {x['contract_id']: x for x in data['contracts']}
    findings = {x['finding_id']: x for x in data['findings']}
    evidence = {x['evidence_id']: x for x in data['evidence']}
    for name, index in [('cases', cases), ('contracts', contracts), ('findings', findings), ('evidence', evidence)]:
        require(len(index) == len(data[name]), 'Duplicate identity in ' + name)
    sources, documents, file_hashes = {}, {}, {}
    for c in contracts.values():
        src = inside(root, c['source']['path'])
        raw = src.read_bytes()
        require(digest(raw) == c['source']['sha256'], 'Source hash mismatch: ' + c['sample_id'])
        require(c['contract_id'] == f"{c['chain']}:{c['id_address']}:sha256:{c['source']['sha256']}", 'Contract identity mismatch')
        require(Path(c['source']['path']).name == c['source']['original_filename'], 'Original filename changed')
        require(c['case_ids'] and set(c['case_ids']) <= cases.keys(), 'Missing case relation')
        sources[c['contract_id']] = (raw, parse(raw.decode()))
        require(set(c['evidence_ids']) <= evidence.keys(), 'Missing contract evidence')
    for case in cases.values():
        require(case['contract_ids'] and set(case['contract_ids']) <= contracts.keys(), 'Missing case component')
        require(all(case['case_id'] in contracts[c]['case_ids'] for c in case['contract_ids']), 'Inconsistent case membership')
        require(set(case['evidence_ids'])<=evidence.keys(),'Missing case evidence')
        require(case['grouping_basis'] == 'shared_retained_poc_path', 'Unknown grouping basis')
        if case['incident_identity_verified']:
            require(case.get('case_review') is not None, 'Incident identity needs an explicit review')
            require(case['case_review']['case_id']==case['case_id'],'Case review belongs to another group')
            require_review(case['case_review'],['incident_identity_verified'])
        if case['component_package_complete']:
            package=case.get('component_package')
            require(package and len(package['nodes'])>=2 and package['edges'], 'Incomplete multi-contract package')
            require(package['case_id']==case['case_id'],'Component package belongs to another group')
            require_review(package,['sources_verified','historical_relationships_verified','call_edges_verified'])
            node_ids={n['node_id'] for n in package['nodes']}
            require(len(node_ids)==len(package['nodes']), 'Duplicate component node')
            require(all(e['from'] in node_ids and e['to'] in node_ids and e['evidence_ids'] for e in package['edges']), 'Invalid component edge')
            for node in package['nodes']:
                require(re.fullmatch('0x[0-9a-f]{40}',node['address']) and node['chain'] and node['role'], 'Invalid component identity')
                require(digest(inside(root,node['source_path']).read_bytes())==node['source_sha256'], 'Component source hash mismatch')
                require(node['evidence_ids'] and set(node['evidence_ids'])<=evidence.keys(), 'Missing component evidence')
            for cid in case['contract_ids']:
                matched=[n for n in package['nodes'] if n.get('contract_id')==cid]
                require(len(matched)==1,'Component package must retain each selected contract role')
                node=matched[0];c=contracts[cid]
                require(node['chain']==c['chain'] and node['address']==c['source_address'] and
                        node['source_path']==c['source']['path'] and node['source_sha256']==c['source']['sha256'],
                        'Component node does not bind the selected source version')
    for e in evidence.values():
        file = inside(root, e['path'])
        if e['path'] not in file_hashes:file_hashes[e['path']]=digest(file.read_bytes())
        require(file_hashes[e['path']] == e['sha256'], 'Evidence file hash mismatch: ' + e['path'])
        if e.get('json_pointer') is not None:
            if e['path'] not in documents:
                documents[e['path']] = load(file)
            try:
                pointer(documents[e['path']], e['json_pointer'])
            except (KeyError, IndexError, TypeError, ValueError) as error:
                raise ValueError('Evidence locator does not resolve: ' + e['evidence_id']) from error
    for f in findings.values():
        require(f['contract_id'] in contracts and f['case_id'] in cases, 'Finding refers to missing contract/case')
        c = contracts[f['contract_id']]
        require(f['context_sha256']==context_hash(cases[f['case_id']],c,policy), 'Finding context changed')
        require(f['case_id'] in c['case_ids'], 'Finding assigned to another incident group')
        require(f['category'] in policy['categories'], 'Category outside versioned profile')
        require(f['coverage_scope'] == 'identified_incident_claim_only', 'Do not claim exhaustive contract coverage')
        require(f['locations'] and set(f['evidence_ids']) <= evidence.keys(), 'Missing finding locations/evidence')
        require(f['root_cause'].strip() and f['call_path'].strip() and f['preconditions'].strip(), 'Incomplete finding explanation')
        require(f['label_sha256'] == label_hash(f), 'Finding changed since its label digest: ' + f['finding_id'])
        raw, parsed = sources[f['contract_id']]
        from bundle_runtime import header_lines
        headers = header_lines(raw.decode())
        lines = parsed['lines']
        code_lines={t[1] for t in parsed['tokens'] if t[0] not in {'{','}',';'}}
        for loc in f['locations']:
            require(loc['path'] == c['source']['path'] and loc['source_sha256'] == c['source']['sha256'], 'Location/source mismatch')
            require(type(loc['start_line']) is int and type(loc['end_line']) is int and
                    1 <= loc['start_line'] <= loc['end_line'] <= len(lines), 'Invalid location range')
            require(loc['roles'] and set(loc['roles']) <= ROLES, 'Unknown root/sink/context role')
            if loc['level'] == 'statement':
                require(loc['start_line'] == loc['end_line'] and loc['start_line'] not in headers, 'Statement points to function header')
                code = lines[loc['start_line'] - 1]
                require(code == loc['code'] and loc['start_line'] in code_lines and loc['function'] is not None and
                        loc['start_line']>loc['function']['body_start_line'], 'Invalid statement text/body')
            elif loc['level'] == 'function':
                require(loc['function'] is not None and loc['start_line'] == loc['function']['start_line'] and
                        loc['end_line'] == loc['function']['end_line'], 'Invalid function location')
            else:
                raise ValueError('Unknown location level')
            if loc['function']:
                actual = function_at(parsed, loc['function']['end_line'])
                require(actual == loc['function'], 'Function span does not match source')
            require(loc['origin'] in {'notion_code_mapping', 'static_review_proposal', 'manual_curation_proposal'}, 'Unknown label origin')
        receipt = f['review_receipt']
        if f['review_status'] == 'confirmed':
            require(receipt is not None and receipt['finding_id'] == f['finding_id'] and receipt['label_sha256'] == f['label_sha256'], 'Missing or stale approval receipt')
            checks = receipt.get('checks', {})
            require(all(checks.get(k) is True for k in policy['approval_checks']), 'Incomplete approval checks')
            require(receipt.get('reviewer') and receipt.get('independent_reviewer') and
                    receipt['reviewer'] != receipt['independent_reviewer'], 'Independent reviewer required')
            require(receipt.get('evidence_ids') and set(receipt['evidence_ids']) <= set(f['evidence_ids']), 'Approval evidence missing')
            require(c['saved_compile']['passed'] is True, 'Confirmed tooling profile requires saved exact-source compile pass')
            require(f['preconditions_status']=='explicitly_curated','Explicit preconditions must be recorded before confirmation')
            case=cases[f['case_id']]
            require(case['incident_identity_verified'] is True, 'Confirmed export requires reviewed incident identity')
            if case['scope']!='single_target_candidate':
                require(case['component_package_complete'] is True, 'Confirmed multi-contract export requires reviewed components/call edges')
        else:
            require(f['review_status'] in {'proposed','held'} and receipt is None, 'Unapproved proposal must not claim confirmation')
    require(all(c['negative_label'] is None for c in contracts.values()), 'Unlabeled contracts are not negative examples')
    assessments=data['assessments']
    require(len(assessments)==len(contracts) and {a['contract_id'] for a in assessments}==contracts.keys(),'Each contract needs exactly one assessment')
    for a in assessments:
        require(a['negative_label'] is None and set(a['finding_ids'])=={f['finding_id'] for f in findings.values() if f['contract_id']==a['contract_id']},'Assessment finding/negative label mismatch')
    return {'cases': len(cases), 'contracts': len(contracts), 'findings': len(findings), 'evidence': len(evidence)}


def build(root):
    root = Path(root).resolve()
    policy, curation, decisions = load(root/POLICY), load(root/CURATION), load(root/RECEIPTS)
    require(policy['profile'] == 'incident-evidence-v2' and policy['require_exploit_replay'] is False, 'Unexpected release policy')
    audit_data = load(root/AUDIT/'audit.json')
    audits = {c['sample_id']: c for c in audit_data['cases']}
    prior_doc=load(root/REVIEW)
    prior = prior_doc['cases']
    for p,h in prior_doc['locked_baseline_inputs'].items():
        require(digest((root/p).read_bytes())==h,'Historical baseline input changed: '+p)
    require(len(audits) == len(prior) == 265 and set(audits) == {c['sample_id'] for c in prior}, 'Expected all265 identities')
    snapshots = load(root/SNAPSHOT)
    input_paths = [POLICY, CURATION, RECEIPTS, SCHEMA, REVIEW, SNAPSHOT, AUDIT/'audit.json',
                   AUDIT/'summary.json', AUDIT/'github_poc_tree_snapshot.json',
                   Path('labels/notion_taxonomy_policy_2026-12-06.json'),
                   Path('dataset_bundles_2026-12-05/01_verified/final.json'),
                   Path('_tools/build_dataset_v2.py'),Path('_tools/solidity_locations.py'),Path('_tools/audit_evidence_chain.py')]
    input_hashes = {str(p): digest((root/p).read_bytes()) for p in input_paths}
    files = {}; evidence = {}; cached_sources = {}; prior_index = {r['sample_id']: i for i, r in enumerate(prior)}
    document_cache={str(SNAPSHOT):snapshots,str(REVIEW):{'cases':prior},str(AUDIT/'audit.json'):audit_data}

    def ev(kind, path, json_pointer=None):
        path = str(path)
        if path not in files:
            files[path] = digest(inside(root, path).read_bytes())
        key = 'evidence_' + digest(canonical([kind, path, json_pointer, files[path]]))[:24]
        record = {'evidence_id': key, 'kind': kind, 'path': path, 'sha256': files[path], 'json_pointer': json_pointer}
        if json_pointer is not None:
            if path not in document_cache:document_cache[path]=load(inside(root,path))
            pointer(document_cache[path], json_pointer)
        evidence[key] = record
        return key

    contracts = {}; groups = defaultdict(list); sample_contract = {}
    for index, a in enumerate(audit_data['cases']):
        sid = a['sample_id']; p = a['source_path']; raw = inside(root, p).read_bytes()
        require(digest(raw) == a['source_sha256'], 'Audit source changed: ' + sid)
        require(a['source_hash_integrity'] and a['poc_git_blob_integrity'] and a['poc_live_blob_equals_saved'], 'Source/PoC audit failed: ' + sid)
        cid = f"{a['chain']}:{a['id_address']}:sha256:{a['source_sha256']}"
        case_id = 'case_' + digest(a['poc_key'].encode())[:24]
        ids = [ev('verified_source', p), ev('saved_poc', SNAPSHOT, '/pocs/'+escape(a['poc_key'])),
               ev('evidence_chain_audit', AUDIT/'audit.json', '/cases/'+str(index)),
               ev('prior_static_review', REVIEW, '/cases/'+str(prior_index[sid]))]
        cap = snapshots['cases'][sid]
        if a['notion_snapshot_present']:
            ids.append(ev('saved_notion_page', SNAPSHOT, '/pages/'+escape(cap['page_id'])))
        sm = a['source_metadata']
        if sm.get('path'):
            ids.append(ev('verified_source_metadata', sm['path']))
        r = prior[prior_index[sid]]
        compiled = r['saved_compile']
        if r['saved_compile_passed']:
            require(compiled and compiled['source_sha256'] == a['source_sha256'], 'Stale saved compile')
        contract = {'contract_id': cid, 'sample_id': sid, 'case_ids': [case_id], 'project': a['project'],
                    'chain': a['chain'], 'id_address': a['id_address'], 'source_address': a['source_address'],
                    'source': {'path': p, 'sha256': a['source_sha256'], 'explorer_url': a['source_explorer_url'],
                               'original_filename': Path(p).name, 'verified_file_names': a['verified_source_files']},
                    'compiler': snapshots['cases'][sid]['metadata']['compiler'],
                    'saved_compile': {'passed': bool(r['saved_compile_passed']), 'record': compiled, 'rerun': False},
                    'structure': {k: a[k] for k in ['source_layout', 'verified_source_file_count', 'contract_definition_count',
                                                  'library_definition_count', 'interface_definition_count', 'architecture',
                                                  'logic_scope', 'logic_scope_reason', 'logic_scope_origin']},
                    'binding': {'scope': a['poc_source_binding_scope'], 'state': a['target_evidence_state'],
                                'historical': r['historical_binding'], 'legacy_historical': r['legacy_historical_binding'],
                                'runtime_source_equality_verified': False},
                    'evidence_ids': sorted(ids), 'historical_baseline33_member': a['in_final33'],
                    'prior_disposition': a['current_pr4_disposition'], 'negative_label': None,
                    'description_semantics_from_prior_review': a['description_semantics_from_prior_review']}
        require(cid not in contracts, 'Duplicate contract version identity')
        contracts[cid] = contract;sample_contract[sid] = cid;groups[case_id].append(cid)
        cached_sources[cid] = parse(raw.decode())
    cases = []
    for case_id, cids in sorted(groups.items()):
        member = audits[contracts[cids[0]]['sample_id']]
        members = [audits[contracts[c]['sample_id']] for c in cids]
        case_evidence = sorted({e for cid in cids for e in contracts[cid]['evidence_ids']})
        paths = {a['poc_key'] for a in members}
        require(len(paths) == 1, 'Case grouped by different PoC paths')
        multiple = any(a['logic_scope'].startswith('multi_contract') for a in members)
        cases.append({'case_id': case_id, 'project_names': sorted({a['project'] for a in members}),
                      'contract_ids': sorted(cids), 'grouping_basis': 'shared_retained_poc_path',
                      'incident_identity_verified': False,
                      'poc': {'path': member['poc_key'], 'url': member['poc_immutable_url'],
                              'sha256': member['poc_sha256'], 'git_commit': member['poc_live_commit'],
                              'tree_observed_at': member['poc_live_checked_at'], 'exploit_replayed': False},
                      'notion_urls': sorted({a['notion_url'] for a in members if a['notion_url']}),
                      'scope': 'multi_contract_candidate' if multiple else 'single_target_candidate' if len(cids)==1 else 'multiple_targets_scope_unresolved',
                      'component_package_complete': False if multiple or len(cids)>1 else None,
                      'component_requirements': [{'sample_id': a['sample_id'], 'description': a['logic_scope_reason'],
                                                 'status': 'requires_component_and_call_edge_review'}
                                                for a in members if a['logic_scope'].startswith('multi_contract')],
                      'call_path_assessments': [{'contract_id': sample_contract[a['sample_id']], 'text': a['saved_static_call_path'],
                                                'verification': 'retained_static_assessment_not_dynamic_trace'} for a in members],
                      'evidence_ids': case_evidence,
                      'grouping_review_note': 'Shared PoC is a grouping seed. A test file may cover several attacks/blocks; review case identity and component roles before splitting evaluation data.'})

    case_index={c['case_id']:c for c in cases}
    reviewed_cases=set()
    for review in curation['case_reviews']:
        key=review['case_id'];require(key in case_index and key not in reviewed_cases,'Unknown/duplicate case review')
        reviewed_cases.add(key);require_review(review,['incident_identity_verified'])
        case_index[key]['incident_identity_verified']=True
        case_index[key]['case_review']=copy.deepcopy(review)
    packaged=set()
    for package in curation['component_packages']:
        key=package['case_id'];require(key in case_index and key not in packaged,'Unknown/duplicate component package')
        packaged.add(key);require_review(package,['sources_verified','historical_relationships_verified','call_edges_verified'])
        current=copy.deepcopy(package)
        for record in current['nodes']+current['edges']:
            refs=record.pop('evidence_refs')
            require(refs,'Component/edge evidence is required')
            record['evidence_ids']=[ev(x['kind'],x['path'],x.get('json_pointer')) for x in refs]
        case_index[key]['component_package']=current
        case_index[key]['component_package_complete']=True

    findings = []
    for r in prior:
        if r['status'] != 'proposed':
            continue
        sid = r['sample_id']; cid = sample_contract[sid]; c = contracts[cid];a = audits[sid]
        variants = [('imported_claim', r['proposed_lines'], r['root_lines'], r['sink_lines'], r['context_lines'], r['root_cause'])]
        if r['project'] == 'Akutar NFT':
            variants = [
                ('push_refund_dos', [602,603], [602,603], [602], [], 'A bidder can revert a push refund and block processing of subsequent refunds.'),
                ('project_funds_counter_lock', [617], [617], [617], [], 'The refund progress counter is incompatible with totalBids, preventing project fund withdrawal.'),
            ]
        for key, selected, roots, sinks, context, root_cause in variants:
            f = {'finding_id': 'finding_'+digest((sid+'|'+key).encode())[:24], 'case_id': c['case_ids'][0], 'contract_id': cid,
                 'category': r['notion_category'], 'category_profile': 'notion-primary-vuln-v1',
                 'root_cause': root_cause,
                 'preconditions': 'Not separately adjudicated. Review the retained PoC setup, fork block, balances, approvals and incident state.',
                 'preconditions_status':'requires_explicit_review', 'counterevidence':r['counterevidence'],
                 'call_path': r['static_call_path'], 'coverage_scope': 'identified_incident_claim_only',
                 'claim_granularity': 'separate_known_mechanism' if key!='imported_claim' else 'imported_claim_group_requires_review',
                 'notion_type_raw': r['notion_type_raw'], 'notion_root_cause_raw': r['notion_root_cause_raw'],
                 'evidence_ids': c['evidence_ids'], 'locations': [], 'review_status': 'proposed', 'review_receipt': None,
                 'source_assessment': {'kind': 'imported_static_proposal', 'review_date': '2026-12-06',
                                       'human_approved': False, 'prior_source_path': str(REVIEW), 'sample_id': sid},
                 'evidence_gaps': a['missing_or_review_items'], 'exploit_replayed': False}
            positions = sorted(set(selected+roots+sinks+context))
            for n in positions:
                fn = function_at(cached_sources[cid], n)
                direct = any(len(m['hits'])==1 and m['hits'][0]['flatten_line']==n for m in a['explicit_annotation_mappings'])
                fn_supported = fn is not None and any(h.get('flatten_line')==fn['start_line'] and h.get('owner')==fn['contract']
                                                     for m in a['function_mappings'] for h in m['hits'])
                roles = [role for role, seq in [('root',roots),('sink',sinks),('context',context)] if n in seq]
                if not roles:roles=['context']
                f['locations'].append({'level': 'statement', 'path': c['source']['path'], 'source_sha256': c['source']['sha256'],
                                       'start_line': n, 'end_line': n, 'code': cached_sources[cid]['lines'][n-1],
                                       'roles': roles, 'scored': n in selected, 'function': fn,
                                       'original_source': raw_location(cached_sources[cid],n,c['source']['verified_file_names']),
                                       'origin': 'notion_code_mapping' if direct else 'static_review_proposal',
                                       'notion_support': 'explicit_function_or_statement' if direct or fn_supported else
                                                         'retained_description_without_exact_function_mapping' if a['notion_snapshot_present'] else 'no_retained_notion_page'})
            f['context_sha256']=context_hash(case_index[f['case_id']],c,policy)
            f['label_sha256'] = label_hash(f)
            findings.append(f)

    # New manual findings can be added without rewriting historical labels.
    for addition_index,addition in enumerate(curation['additional_findings']):
        sid = addition['sample_id'];require(sid in sample_contract, 'Unknown curated target')
        cid = sample_contract[sid];c=contracts[cid];parsed=cached_sources[cid]
        require(addition.get('evidence_notes') and addition.get('finding_key'), 'Record manual finding evidence and stable key')
        f={'finding_id':'finding_'+digest((sid+'|manual|'+addition['finding_key']).encode())[:24],
           'case_id':c['case_ids'][0],'contract_id':cid,'category':addition['category'],'category_profile':policy['profile'],
           'root_cause':addition['root_cause'],'preconditions':addition['preconditions'],
           'preconditions_status':'explicitly_curated','counterevidence':addition['counterevidence'],'call_path':addition['call_path'],
           'coverage_scope':'identified_incident_claim_only','claim_granularity':'manual_finding',
           'notion_type_raw':audits[sid]['notion_type_raw'],'notion_root_cause_raw':audits[sid]['notion_root_cause_raw'],
           'evidence_ids':sorted(set(c['evidence_ids'])|{ev('manual_finding',CURATION,'/additional_findings/'+str(addition_index))}),
           'locations':[], 'review_status':'proposed','review_receipt':None,
           'source_assessment':{'kind':'manual_curation_proposal','evidence_notes':addition['evidence_notes']},
           'evidence_gaps':audits[sid]['missing_or_review_items'],'exploit_replayed':False}
        f['locations']=manual_locations(c,parsed,addition['locations'])
        f['context_sha256']=context_hash(case_index[f['case_id']],c,policy)
        f['label_sha256']=label_hash(f);findings.append(f)

    by_id={f['finding_id']:f for f in findings}
    require(len(by_id)==len(findings),'Duplicate finding identity')
    updated=set()
    for i,update in enumerate(curation['finding_updates']):
        key=update['finding_id'];require(key in by_id and key not in updated,'Unknown/duplicate finding update')
        updated.add(key);require(update.get('evidence_notes'),'Record the evidence supporting a finding update')
        allowed={'finding_id','root_cause','preconditions','counterevidence','call_path','category','locations','disposition','evidence_notes'}
        require(set(update)<=allowed,'Unsupported finding update field')
        f=by_id[key]
        for field in ['root_cause','preconditions','counterevidence','call_path','category']:
            if field in update:
                require(isinstance(update[field],str) and update[field].strip(),'Empty finding update')
                f[field]=update[field]
        if 'preconditions' in update:f['preconditions_status']='explicitly_curated'
        if 'locations' in update:f['locations']=manual_locations(contracts[f['contract_id']],cached_sources[f['contract_id']],update['locations'])
        if 'disposition' in update:
            require(update['disposition'] in {'proposed','held'},'Invalid curation disposition')
            f['review_status']=update['disposition']
        f['evidence_ids']=sorted(set(f['evidence_ids'])|{ev('manual_finding_adjudication',CURATION,'/finding_updates/'+str(i))})
        f['source_assessment']['adjudication_notes']=update['evidence_notes']
        f['label_sha256']=label_hash(f)
    seen=set()
    for receipt in decisions['receipts']:
        key=receipt['finding_id'];require(key in by_id and key not in seen,'Unknown/duplicate review receipt')
        require(by_id[key]['review_status']=='proposed','Held finding cannot be confirmed')
        seen.add(key);by_id[key]['review_status']='confirmed';by_id[key]['review_receipt']=copy.deepcopy(receipt)
    assessments=[]
    for r in prior:
        a=audits[r['sample_id']]
        assessments.append({'sample_id':r['sample_id'],'contract_id':sample_contract[r['sample_id']],
                            'prior_disposition':r['status'],'negative_label':None,
                            'finding_ids':[f['finding_id'] for f in findings if f['contract_id']==sample_contract[r['sample_id']]],
                            'missing_or_review_items':a['missing_or_review_items'],'prior_evidence_gap':r.get('evidence_gap',''),
                            'description_semantics':a['description_semantics_from_prior_review'],
                            'requires_notion_image_review':a['notion_image_block_count']>0,
                            'release_status':'requires_review'})
    data={'schema_version':'2.0.0','release':'0.1.0-review','profile':policy['profile'],
          'status':'proposed_for_user_review','case_identity_status':'provisional_poc_groups',
          'coverage_scope':'identified_incident_claims_not_all_vulnerabilities',
          'cases':cases,'contracts':list(contracts.values()),'findings':findings,
          'assessments':assessments,'evidence':list(evidence.values())}
    counts=validate_dataset(root,data,policy)
    # Optional declarative schema validation; semantic checks above always run.
    try:import jsonschema
    except ImportError:pass
    else:jsonschema.Draft202012Validator(load(root/SCHEMA)).validate(data)
    gt=export_statements(findings,contracts,root)
    root_gt=export_statements(findings,contracts,root,roots_only=True)
    funcs=export_functions(findings,contracts)
    confirmed_gt=export_statements(findings,contracts,root,confirmed=True)
    confirmed_fn=export_functions(findings,contracts,confirmed=True)
    multi=[case for case in cases if case['scope']!='single_target_candidate']
    baseline_ids={a['sample_id'] for a in audits.values() if a['in_final33']}
    baseline_json=load(root/'dataset_bundles_2026-12-05/01_verified/final.json')
    actual_baseline={Path(e['path']).parts[-3]+'_'+Path(e['path']).parts[-2]+'.sol' for e in baseline_json}
    require(baseline_ids==actual_baseline and len(actual_baseline)==33,'Historical final33 membership changed')
    output={BASE/'dataset.json':encoded(data), BASE/'views/statement_proposed.smartbugs.json':encoded(gt),
            BASE/'views/statement_roots_proposed.smartbugs.json':encoded(root_gt),
            BASE/'views/function_proposed.json':encoded({'path_base':'repository_root','status':'proposed','entries':funcs}),
            BASE/'views/multi_contract_proposed.json':encoded({'status':'proposed_components_incomplete','cases':multi}),
            BASE/'views/statement_confirmed.smartbugs.json':encoded(confirmed_gt),
            BASE/'views/function_confirmed.json':encoded({'path_base':'repository_root','status':'confirmed_by_receipt','entries':confirmed_fn}),
            BASE/'cases.csv':csv_bytes([{k:v for k,v in c.items() if k not in {'call_path_assessments','evidence_ids'}} for c in cases]),
            BASE/'contracts.csv':csv_bytes([{'sample_id':c['sample_id'],'contract_id':c['contract_id'],'case_ids':c['case_ids'],
                                            'project':c['project'],'source_path':c['source']['path'],'source_sha256':c['source']['sha256'],
                                            'source_address':c['source_address'],'prior_disposition':c['prior_disposition'],
                                            'historical_baseline33_member':c['historical_baseline33_member'],**c['structure']} for c in contracts.values()]),
            BASE/'findings.csv':csv_bytes([{'finding_id':f['finding_id'],'sample_id':contracts[f['contract_id']]['sample_id'],
                                          'case_id':f['case_id'],'category':f['category'],'root_cause':f['root_cause'],
                                          'positions':[{'level':l['level'],'start_line':l['start_line'],'end_line':l['end_line'],'roles':l['roles'],'scored':l['scored']} for l in f['locations']],
                                          'review_status':f['review_status'],'label_sha256':f['label_sha256'],'evidence_gaps':f['evidence_gaps']} for f in findings]),
            BASE/'review_queue.csv':csv_bytes(assessments)}
    catalog=['# Catalog 265 ID\n',
             'Tất cả ID được giữ để review. `candidate` là nhãn đề xuất; `legacy33` là membership lịch sử. Không có nhãn safe/negative tự động.\n',
             '| # | Dự án | Chain/address | Source | Notion | Scope theo hồ sơ | Finding | Trạng thái cũ |',
             '|---:|---|---|---|---|---|---:|---|']
    for i,a in enumerate(audit_data['cases'],1):
        cid=sample_contract[a['sample_id']];c=contracts[cid]
        count=sum(f['contract_id']==cid for f in findings)
        source='['+c['source']['original_filename']+'](../'+c['source']['path']+')'
        notion='[Có]('+a['notion_url']+')' if a['notion_url'] else 'Chưa gắn'
        catalog.append(f"| {i} | {a['project'].replace('|','/')} | `{a['chain']}:{a['id_address']}` | {source} | {notion} | {a['logic_scope']} | {count} | {a['current_pr4_disposition']}"+(' / legacy33' if a['in_final33'] else '')+' |')
    output[BASE/'CATALOG.md']=('\n'.join(catalog)+'\n').encode()
    manifest={'schema_version':'2.0.0','release':data['release'],'status':data['status'],'counts':{**counts,
              'assessments':len(assessments),'statement_proposed_contracts':len(gt),
              'statement_proposed_positions':sum(len(v['lines']) for e in gt for v in e['vulnerabilities']),
              'root_statement_contracts':len(root_gt),'function_proposed_contracts':len({r['contract_id'] for r in funcs}),
              'function_proposed_entries':len(funcs),'multi_contract_or_multiple_target_groups':len(multi),
              'confirmed_findings':sum(f['review_status']=='confirmed' for f in findings),
              'held_findings':sum(f['review_status']=='held' for f in findings),
              'confirmed_statement_contracts':len(confirmed_gt),'historical_baseline33':len(baseline_ids)},
              'input_sha256':input_hashes,'source_sha256':{c['source']['path']:c['source']['sha256'] for c in contracts.values()},
              'generated_sha256':{str(p):digest(raw) for p,raw in output.items()},
              'legacy_final33':{'path':'dataset_bundles_2026-12-05/01_verified/final.json','sha256':input_hashes['dataset_bundles_2026-12-05/01_verified/final.json'],'changed':False},
              'limits':['GT is proposed until a matching independent review receipt exists.',
                        '243 groups are seeded by PoC paths and need incident identity review.',
                        'Multi-contract component/call-edge packages are not marked complete.',
                        'Unknown labels are not safe/negative examples; coverage is not exhaustive.',
                        'No new compiler run, exploit replay or RPC query.']}
    output[BASE/'manifest.json']=encoded(manifest)
    return output, manifest


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1])
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args();root=args.root.resolve()
    outputs,manifest=build(root)
    for rel,raw in outputs.items():
        path=root/rel
        if args.check:require(path.is_file() and path.read_bytes()==raw,'Missing/stale dataset output: '+str(rel))
        else:path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw)
    print(json.dumps({'result':'passed' if args.check else 'written',**manifest['counts']},ensure_ascii=False))


if __name__=='__main__':
    main()
