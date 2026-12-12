"""Build and check a portable, versioned metadata catalog without network access."""
import argparse
import csv
import hashlib
import io
import json
from collections import Counter, defaultdict
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
CAT = ROOT / 'ground_truth/canonical.json'
ROUND = 'report/manual_gt_round2_2026-12-09/'
SINGLE = 'single_target_logic_in_current_static_review'
MULTI = 'multi_contract_logic'


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encode(obj):
    return (json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True) + '\n').encode()


def read(path):
    return json.loads(path.read_bytes())


def table(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


def keyed(rows, field):
    result = {}
    for row in rows:
        key = row[field]
        require(key and key not in result, f'Duplicate or empty {field}: {key}')
        result[key] = row
    return result


def restored_packages(index):
    packages = read(ROOT / 'metadata/restored_packages.json')['packages']
    missing = {k for k, x in index.items() if x['original_source_available'] == 'False'}
    require(set(packages) == missing and len(missing) == 6, 'Restored inventory')
    for sid, package in packages.items():
        row = index[sid]
        folder = (ROOT / row['labeled_path']).parents[1] / 'source'
        require(folder.resolve().is_relative_to(ROOT), sid)
        require(package['labeled_sha256'] == row['labeled_sha256'] and
                len(package['files']) == int(row['original_source_files']), sid)
        hashes = {}
        for path in folder.rglob('*'):
            require(not path.is_symlink(), sid)
            if path.is_file():
                hashes[path.relative_to(folder).as_posix()] = digest(path.read_bytes())
        require(hashes == package['files'], f'Restored file mismatch {sid}')
    return packages


def snapshot(source):
    inputs = ['dataset_v2/dataset.json', 'dataset_v2/policy.json',
              ROUND+'cases_265.csv', ROUND+'decisions.json']
    review = keyed(table(source/inputs[2]), 'sample_id')
    data = read(source/inputs[0])
    contracts = keyed(data['contracts'], 'contract_id')
    origins = {}
    for finding in data['findings']:
        sid = contracts[finding['contract_id']]['sample_id']
        for loc in finding['locations']:
            if loc['level'] != 'statement':
                continue
            require(loc['source_sha256'] == review[sid]['source_sha256'], sid)
            key = sid, loc['start_line'], finding['category']
            value = {'origin': loc['origin'], 'roles': loc['roles']}
            require(origins.setdefault(key, value) == value, f'Ambiguous origin {key}')
    index = keyed(table(ROOT/'csv/index_all.csv'), 'sample_id')
    require(index.keys() == review.keys(), 'Different sample inventories')
    restored = restored_packages(index)
    statements = keyed(read(ROOT/'labels/05_eval_statement_smartbugs.json'), 'path')
    compile_rows = keyed(table(ROOT/'csv/compile_report.csv'), 'sample_id')
    refs = defaultdict(dict)
    for label in sorted((ROOT/'labels').glob('*.json')):
        data = read(label)
        entries = data if isinstance(data,list) else data['entries']
        for i, entry in enumerate(entries):
            key = entry['path']
            refs[key][label.name[:2]] = 'labels/'+label.name+('#/' if isinstance(data,list) else '#/entries/')+str(i)
    records = []
    for sid, row in sorted(index.items()):
        r = review[sid]
        require(row['labeled_sha256'] == r['source_sha256'] and
                row['address'] == r['id_address'] and row['case_id'] == r['case_id']
                and row['category'] == r['category'], sid)
        require(not row['notion_url'] or row['notion_url'] == r['notion_url'], sid)
        annotations = []
        entry = statements.get(row['labeled_path'], {})
        for group in entry.get('vulnerabilities', []):
            for line in group['lines']:
                key = sid, line, group['category']
                annotations.append({'category': group['category'], **origins[key]})
        c = compile_rows[sid]
        scope = {SINGLE:'single_contract', MULTI:'multi_contract'}.get(row['logic_scope'], 'unresolved')
        records.append(dict(sample_id=sid, project=row['project'], chain=row['chain'],
            address=row['address'], source_address=r['source_address'], path=row['labeled_path'],
            sha256=r['source_sha256'], case_id=r['case_id'], case_kind=r['case_kind'],
            incident_date=row['incident_date'], date_source=row['date_source'],
            scope=scope, scope_evidence=row['logic_scope'], case_scope=row['case_scope'],
            deployment=r['deployment_assessment_retained'], layout=r['source_file_layout'],
            original_available=sid in restored or row['original_source_available']=='True',
            notion_url=r['notion_url'] or None, notion_level=r['notion_location_level'],
            notion_link_recovered=bool(r['notion_url'] and not row['notion_url']),
            binding=r['binding_scope'], claim_status=r['source_claim_status'],
            review_blocker=r['primary_blocker'] or None, category=r['category'] or None,
            static_ready=r['static_package_ready']=='True', baseline=r['in_final33']=='True',
            formally_confirmed=r['formal_confirmed']=='True',
            compile_pass=c['solc_ok']=='1', previous_pass=c['saved_receipt']=='True',
            compiler=c['version_used'], version_override=c['version_overridden']=='1',
            label_refs=refs[row['labeled_path']], statements=annotations))
    return dict(version='0.1.0-draft', taxonomy=read(source/inputs[1])['categories'],
                reviewed_at=read(source/inputs[3])['reviewed_at_utc'],
                upstream_sha256={p:digest((source/p).read_bytes()) for p in inputs},
                records=records)


def validate(doc):
    schema = read(ROOT/'schemas/catalog.schema.json')
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema).validate(doc)
    records = doc['records']
    by_id = keyed(records, 'sample_id')
    by_path = keyed(records, 'path')
    index = keyed(table(ROOT/'csv/index_all.csv'), 'sample_id')
    runs = keyed(table(ROOT/'csv/compile_report.csv'), 'sample_id')
    require(index.keys() == runs.keys() == by_id.keys(), 'Missing sample or compile record')
    require(len(by_id)==265, 'Unexpected inventory size for this snapshot')
    restored = restored_packages(index)
    for sid, r in by_id.items():
        x, c = index[sid], runs[sid]
        for field in ('chain', 'project', 'address', 'incident_date', 'case_scope', 'date_source'):
            require(r[field] == x[field], f'{sid} {field}')
        require(r['original_available'] == (sid in restored or x['original_source_available']=='True'), sid)
        require(r['notion_link_recovered'] == bool(r['notion_url'] and not x['notion_url'])
                and (not x['notion_url'] or r['notion_url'] == x['notion_url']), sid)
        path = (ROOT/r['path']).resolve()
        require(path.is_relative_to(ROOT) and path.parent.name=='labeled', sid)
        require(r['path']==x['labeled_path']==c['labeled_path'] and
                digest(path.read_bytes())==r['sha256']==x['labeled_sha256'], sid)
        require(c['solc_ok'] in ('0','1') and r['compile_pass']==(c['solc_ok']=='1')
                and c['version_used']==r['compiler'] and c['version_overridden']==str(int(r['version_override']))
                and c['saved_receipt']==x['saved_compile_passed']==str(r['previous_pass']), sid)
        require(r['scope_evidence']==x['logic_scope'] and r['scope']==
                {SINGLE:'single_contract', MULTI:'multi_contract'}.get(x['logic_scope'],'unresolved'), sid)
        require(r['case_id']==x['case_id'] and r['category']==(x['category'] or None)
                and (not r['category'] or r['category'] in doc['taxonomy']),sid)
        require(not r['formally_confirmed'] and x['formal_confirmed']=='False', 'Approval review required')
        require(str(r['static_ready'])==x['static_package_ready'] and
                str(r['baseline'])==x['in_locked_baseline'],sid)
    for tier in range(6):
        label, = (ROOT/'labels').glob(f'{tier:02}_*.json')
        obj = read(label)
        entries = obj if tier==5 else obj['entries']
        keyed(entries, 'path')
        pointers = {e['path']:'labels/'+label.name+('#/' if tier==5 else '#/entries/')+str(i)
                    for i,e in enumerate(entries)}
        require(pointers=={p:r['label_refs'][f'{tier:02}'] for p,r in by_path.items()
                           if f'{tier:02}' in r['label_refs']},'Broken label reference '+label.name)
        if tier==5:
            continue
        members = keyed(obj['entries'],'sample_id')
        require(len(members)==obj['count'], label.name)
        if tier != 3:
            expected = {s for s,r in by_id.items() if
                        [r['formally_confirmed'],r['static_ready'],r['baseline'],False,not r['static_ready']][tier]}
            require(expected==members.keys(),label.name)
        for sid, entry in members.items():
            r=by_id[sid]
            require(entry['path']==r['path'] and entry['source_sha256']==r['sha256'],sid)
    evaluation = keyed(read(ROOT/'labels/05_eval_statement_smartbugs.json'),'path')
    require(evaluation.keys()=={p for p,r in by_path.items() if r['statements']},'Evaluation membership')
    for p, entry in evaluation.items():
        r=by_path[p]
        categories=[g['category'] for g in entry['vulnerabilities'] for _ in g['lines']]
        require(r['static_ready'] and categories==[t['category'] for t in r['statements']],p)


def csv_bytes(rows):
    stream=io.StringIO(newline='')
    writer=csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode()


def export(doc):
    rows=doc['records']
    cases=defaultdict(list)
    hashes=defaultdict(list)
    groups={r['sample_id']:{r['sample_id']} for r in rows}
    for r in rows:
        cases[r['case_id']].append(r['sample_id'])
        hashes[r['sha256']].append(r['sample_id'])
    # Connected components prevent transitive leakage via shared cases and clones.
    for members in [*cases.values(),*hashes.values()]:
        union=set().union(*(groups[s] for s in members))
        for s in union:
            groups[s]=union
    overview=[]; provenance=[]; conflicts=[]; blocked=[]
    for r in rows:
        sid=r['sample_id']
        group=digest('\n'.join(sorted(groups[sid])).encode())
        overview.append({k:v for k,v in sorted(r.items()) if k not in ('statements','label_refs')} |
                        {'group_id':group,'same_source_ids':len(hashes[r['sha256']]),
                         'same_case_ids':len(cases[r['case_id']]),'statement_count':len(r['statements'])})
        if r['review_blocker']=='compile_evidence' and r['compile_pass']:
            blocked.append({'sample_id':sid,'project':r['project'],'action':'reassess_after_compile'})
        for i,t in enumerate(r['statements'],1):
            item=dict(sample_id=sid,ordinal=i,notion_level=r['notion_level'],
                      origin=t['origin'],roles='|'.join(t['roles']),
                      statement_category=t['category'],review_category=r['category'])
            provenance.append(item)
            if t['category']!=r['category'] and (not conflicts or conflicts[-1]['sample_id']!=sid):
                conflicts.append({'sample_id':sid,'project':r['project'],
                                  'statement_category':t['category'],'review_category':r['category']})
    stats=dict(original_available=sum(r['original_available'] for r in rows),
               statement_positions=len(provenance),
               context_only=sum(t['roles']=='context' for t in provenance),
               ready_scope=Counter(r['scope'] for r in rows if r['static_ready']),
               duplicate_source_groups=sum(len(ids)>1 for ids in hashes.values()),
               ids=len(rows),source_hashes=len(hashes),case_groups=len(cases),
               leakage_groups=len({x['group_id'] for x in overview}),
               scope=Counter(r['scope'] for r in rows), origins=Counter(t['origin'] for t in provenance),
               category_conflicts=len(conflicts),reassess_after_compile=len(blocked),
               statement_ids=sum(bool(r['statements']) for r in rows),
               notion_ids=sum(bool(r['notion_url']) for r in rows),
               notion_urls=len({r['notion_url'] for r in rows if r['notion_url']}),
               **{k:sum(r[k] for r in rows) for k in ['compile_pass','previous_pass','baseline',
                  'formally_confirmed','static_ready','notion_link_recovered']})
    files={'metadata/contracts.csv':csv_bytes(overview),'metadata/provenance.csv':csv_bytes(provenance),
           'metadata/category_conflicts.csv':csv_bytes(conflicts),
           'metadata/reassess_after_compile.csv':csv_bytes(blocked),'metadata/summary.json':encode(stats)}
    paths=[ROOT/'metadata/restored_packages.json',ROOT/'csv/index_all.csv',ROOT/'csv/compile_report.csv',ROOT/'schemas/catalog.schema.json',
           *sorted((ROOT/'labels').glob('*.json'))]
    files['metadata/manifest.json']=encode({**{str(p.relative_to(ROOT)):digest(p.read_bytes()) for p in paths},
        'ground_truth/canonical.json':digest(encode(doc)),**{p:digest(b) for p,b in files.items()}})
    return files,stats


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--upstream',type=Path,help='Compare to the original evidence checkout')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--check', action='store_true', help='Check without writing (default)')
    mode.add_argument('--write',action='store_true',help='Regenerate the catalog and derived tables')
    args=parser.parse_args()
    if args.write and not args.upstream:
        parser.error('--write requires --upstream to refresh provenance')
    doc=snapshot(args.upstream) if args.upstream else read(CAT)
    validate(doc)
    files,stats=export(doc)
    files['ground_truth/canonical.json']=encode(doc)
    for name,content in files.items():
        path=ROOT/name
        if args.write:
            path.parent.mkdir(exist_ok=True)
            path.write_bytes(content)
        else:
            require(path.read_bytes()==content,'Stale or modified file: '+name)
    print(json.dumps(stats,indent=2))


if __name__=='__main__':
    main()
