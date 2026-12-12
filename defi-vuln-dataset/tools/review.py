"""Reconcile recorded metadata and inventory the distribution offline."""
import argparse
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

if __package__:
    from . import release as base, build_receipt, restore_packages
else:
    import release as base, build_receipt, restore_packages

ROOT = base.ROOT
OUT = ROOT / 'metadata'
INPUT = 'review_inputs.json'
FINDINGS = 'dataset_v2/findings.csv'
ROUND = base.ROUND + 'cases_265.csv'
AUDIT = 'report/coverage_audit.csv'
FIRST = 'report/manual_gt_2026-12-09/cases_265.csv'
CHAIN = 'report/evidence_chain_2026-12-09/cases_265.csv'
TAXONOMY = 'report/notion_taxonomy_2026-12-06/review.csv'
TASK = {
    'not_established_from_retained_review': 'document_scope',
    'unresolved_vulnerable_target': 'confirm_target_identity',
    'secondary_or_duplicate_target_needs_role_review': 'review_case_membership',
    'offchain_or_privileged_key_issue': 'review_dataset_boundary',
}


MANIFESTS = tuple('dataset_bundles_2026-12-05/' + folder + '/manifest.json'
                  for folder in ('01_verified', '02_ai_labels_need_verification',
                                 '03_missing_evidence_manual_review'))
POLICY = 'labels/notion_taxonomy_policy_2026-12-06.json'
V2 = 'dataset_v2/dataset.json'
FUNCTIONS = 'dataset_v2/views/function_proposed.json'
STATEMENTS = 'dataset_v2/views/statement_proposed.smartbugs.json'


def archive_metadata(upstream, doc):
    """Copy recorded metadata only. Do not infer new labels from source text."""
    catalog = base.keyed(doc['records'], 'sample_id')
    archive = {}
    for path in MANIFESTS:
        cases = base.read(upstream / path)['cases']
        for sid, item in cases.items():
            base.require(sid not in archive and sid in catalog, sid)
            r = catalog[sid]
            base.require(item['chain'] == r['chain'] and item['address'].lower() == r['address']
                         and item['source_sha256'] == r['sha256']
                         and item['bucket'] == Path(path).parent.name, sid)
            tags = sorted({pair[0] for pair in item['input_label_pairs']})
            base.require(all(isinstance(tag, str) and tag for tag in tags), sid)
            archive[sid] = dict(bundle_categories=tags, bundle_label_origin=item['label_origin'],
                                bundle_label_verified=item['label_verified'],
                                bundle_manifest=path)
    base.require(catalog.keys() == archive.keys(), 'Incomplete archive')
    contracts = base.keyed(base.read(upstream / V2)['contracts'], 'sample_id')
    base.require(catalog.keys() == contracts.keys(), 'Different v2 inventory')
    paths = {}
    for sid, obj in contracts.items():
        source = obj['source']
        path = '../../' + source['path']
        base.require(source['sha256'] == catalog[sid]['sha256'] and path not in paths, sid)
        paths[path] = sid
    functions = Counter()
    for entry in base.read(upstream / FUNCTIONS)['entries']:
        sid = entry['sample_id']
        base.require(entry['review_status'] == 'proposed' and
                     entry['contract_id'] == contracts[sid]['contract_id'] and
                     entry['source_sha256'] == catalog[sid]['sha256'], sid)
        functions[sid] += 1
    statements = {}
    for entry in base.read(upstream / STATEMENTS):
        sid = paths[entry['path']]
        base.require(sid not in statements and contracts[sid]['prior_disposition'] == 'proposed', sid)
        statements[sid] = sum(len(g['lines']) for g in entry['vulnerabilities'])
    for sid, item in archive.items():
        item.update(v2_function_entries=functions[sid], v2_statement_entries=statements.get(sid, 0))
    return archive


def notion_codes(raw, mapping):
    # Preserve every mapped term. Never choose a primary tag for an incident.
    tags = [v.strip() for v in (raw or '').split(',') if v.strip()]
    return sorted({mapping[t] for t in tags if t in mapping})


def extract(upstream, doc):
    archived = archive_metadata(upstream, doc)
    mapping = base.read(upstream / POLICY)['synonym_normalization']
    base.require(set(mapping.values()) <= set(doc['taxonomy']), 'Unknown taxonomy code')
    cases = base.keyed(base.table(upstream / ROUND), 'sample_id')
    first, chain, taxonomy = [base.keyed(base.table(upstream / path), 'sample_id')
                              for path in (FIRST, CHAIN, TAXONOMY)]
    base.require(first.keys() == chain.keys() == taxonomy.keys() == cases.keys(),
                 'Different metadata inventories')
    references = defaultdict(set)
    for ref in base.table(upstream / AUDIT):
        if ref['notion_url']:
            references[ref['project'], ref['date']].add(ref['poc_url'])
    categories = defaultdict(set)
    for item in base.table(upstream / FINDINGS):
        categories[item['sample_id']].add(item['category'])
    records = {}
    for r in doc['records']:
        sid = r['sample_id']
        row = cases[sid]
        old, evidence, tax = first[sid], chain[sid], taxonomy[sid]
        for source in (row, old, evidence, tax):
            base.require(source['source_sha256'] == r['sha256'] and
                         source['notion_url'] == (r['notion_url'] or ''), sid)
        base.require(evidence['logic_scope'] == old['logic_scope'] ==
                     row['logic_scope_retained'] == r['scope_evidence'] and
                     evidence['notion_snapshot_present'] == str(bool(r['notion_url'])) and
                     evidence['notion_type_raw'] == tax['notion_type_raw'] and
                     old['prior_category'] == tax['notion_category'] and
                     row['category'] == old['reviewed_category'] == (r['category'] or ''), sid)
        links = json.loads(evidence['notion_github_poc_links'])
        base.require(isinstance(links, list) and links == json.loads(row['notion_github_poc_links']), sid)
        lookup = references[r['project'], r['incident_date'].replace('-', '')]
        mismatch = not r['notion_url'] and bool(lookup) and row['poc_url'] not in lookup
        base.require(not lookup or r['notion_url'] or mismatch, 'Review newly matched link ' + sid)
        base.require(evidence['notion_images_inspected'] in ('True', 'False'), sid)
        records[sid] = dict(
            **archived[sid], notion_category_codes=notion_codes(tax['notion_type_raw'], mapping),
            conflicting_link_candidate=mismatch,
            gaps=json.loads(row['overlapping_gaps']), prior_categories=sorted(categories[sid]),
            round1_category=old['reviewed_category'] or None,
            prior_category=old['prior_category'] or None, legacy_taxonomy_status=tax['status'],
            notion_type_raw=tax['notion_type_raw'] or None,
            notion_image_count=int(evidence['notion_image_block_count']),
            notion_images_inspected=evidence['notion_images_inspected'] == 'True',
            notion_link_count=len(links), notion_link_status=row['notion_poc_status'],
            contract_definition_count=int(evidence['contract_definition_count']),
            library_definition_count=int(evidence['library_definition_count']),
            interface_definition_count=int(evidence['interface_definition_count']),
            scope_origin=evidence['logic_scope_origin'], cohort=row['cohort'][:2],
            case_target_count=int(evidence['same_poc_target_count']))
    return dict(records=records, sha256={f: base.digest((upstream / f).read_bytes())
                                        for f in (ROUND, FINDINGS, FIRST, CHAIN, TAXONOMY, AUDIT,
                                                  *MANIFESTS, POLICY, V2, FUNCTIONS, STATEMENTS)})


def enrich(rows, inputs, static):
    # Preserve empty values as unknowns. A Notion tag is not a reviewed category.
    catalog = base.keyed(base.table(OUT / 'contracts.csv'), 'sample_id')
    result = []
    for row in rows:
        sid = row['sample_id']
        e = inputs[sid]
        base.require(e['round1_category'] == row['category'], sid)
        base.require(e['bundle_label_verified'] is False and
                     (e['notion_type_raw'] or not e['notion_category_codes']), sid)
        for key in ('v2_function_entries', 'v2_statement_entries'):
            base.require(type(e[key]) is int and e[key] >= 0, sid)
        if row['static_ready']:
            base.require(static[sid]['category'] == row['category'], sid)
        labels = {t['category'] for t in row['statements']}
        if labels:
            base.require(labels == {e['prior_category']} == set(e['prior_categories']), sid)
        if not row['notion_url']:
            base.require(not e['notion_type_raw'] and not e['notion_link_count']
                         and not e['notion_image_count'], sid)
        base.require(e['case_target_count'] == int(catalog[sid]['same_case_ids']), sid)
        base.require(not e['conflicting_link_candidate'] or not row['notion_url'], sid)
        state = 'reviewed' if row['static_ready'] else 'recorded'
        if not row['category']:
            state = 'no_catalog_with_notion' if e['notion_type_raw'] else 'no_catalog_or_notion_tag'
        elif labels and labels != {row['category']}:
            state = 'reviewed_override'
        base.require(e['cohort'] == Path(e['bundle_manifest']).parent.name[:2], sid)
        fields = {k: json.dumps(e[k]) if isinstance(e[k], list) else e[k]
                  for k in sorted(e) if k not in ('gaps', 'prior_categories')}
        result.append(dict(**catalog[sid], **fields, category_status=state,
                           notion_status='snapshot' if row['notion_url'] else 'no_snapshot',
                           source_status='packaged' if row['original_available'] else 'labeled_only',
                           blocker_status='recorded' if row['review_blocker'] else 'none_recorded'))
    return result


def remaining(gaps, passed):
    return [g for g in gaps if not (passed and g == 'no_saved_compile_pass')]


def reconcile(rows, inputs, static):
    queue, decisions = [], []
    base.require(set(inputs) == {r['sample_id'] for r in rows}, 'Review inventory')
    for r in rows:
        sid = r['sample_id']
        entry = inputs[sid]
        categories = sorted({s['category'] for s in r['statements']})
        conflict = bool(categories and categories != [r['category']])
        unresolved = r['scope'] == 'unresolved'
        if not (conflict or unresolved):
            continue
        if conflict:
            base.require(categories == entry['prior_categories'], sid)
            base.require(static[sid]['category'] == r['category'], sid)
            base.require(entry['round1_category'] == r['category'] and
                         entry['prior_category'] == categories[0] and len(categories) == 1, sid)
            decisions.append(dict(sample_id=sid, project=r['project'],
                                  prior_and_05='|'.join(categories),
                                  round1_category=entry['round1_category'],
                                  round2_and_01=r['category'],
                                  catalog_category=r['category'],
                                  metadata_decision='use_reviewed_category',
                                  scoring_status='hold_for_independent_review'))
        gaps = entry['gaps']
        left = remaining(gaps, r['compile_pass'])
        reassess = r['review_blocker'] == 'compile_evidence' and r['compile_pass']
        if reassess:
            base.require('no_saved_compile_pass' in gaps and not r['previous_pass'], sid)
        tasks = []
        if conflict:
            tasks.append('independent_category_review')
        if unresolved:
            tasks.append(TASK[r['scope_evidence']])
        queue.append(dict(sample_id=sid, project=r['project'], case_id=r['case_id'],
                          tasks='|'.join(tasks), scope_evidence=r['scope_evidence'],
                          recorded_blocker=r['review_blocker'], compile_pass=r['compile_pass'],
                          reassess_after_compile=reassess, recorded_gaps='|'.join(gaps),
                          remaining_gaps='|'.join(left), static_ready=r['static_ready'],
                          status='pending'))
    return queue, decisions


def notice_hint(text):
    """Identify text worth reviewing without assigning a license to the file."""
    text = ' '.join(text.lower().split())
    if 'permission is hereby granted' in text and 'mit license' in text:
        return 'mit_grant_text'
    if 'licensed under the apache license, version 2.0' in text:
        return 'apache_notice'
    if 'under the terms of the gnu general public license' in text:
        return 'gpl_notice'
    if 'spdx-licence-identifier:' in text:
        return 'nonstandard_marker'
    if 'original credit' in text and 'mit license' in text:
        return 'credit_reference'
    if 'mit license' in text:
        return 'mit_reference'
    return 'no_pattern_match'


def package_notices(licenses, bundles):
    by_id = defaultdict(list)
    for item in licenses:
        by_id[item['sample_id']].append(item)
    base.require(by_id.keys() == base.keyed(bundles, 'sample_id').keys(), 'License inventory')
    results = []
    for bundle in bundles:
        sid = bundle['sample_id']
        files = by_id[sid]
        flat, = [f for f in files if f['layout'] == 'labeled']
        sources = [f for f in files if f['layout'] == 'source']
        base.require(len(sources) == bundle['packaged_files'] and len(files) == len(sources)+1, sid)
        source_tags = {tag for f in sources for tag in json.loads(f['declarations'])}
        flat_tags = set(json.loads(flat['declarations']))
        missing = [f for f in files if f['marker_status'] == 'missing']
        hints = Counter(f['notice_hint'] for f in missing)
        restrictions = sum(f['marker_status'] == 'explicit_restriction_or_unknown' for f in files)
        tasks = []
        if missing:
            tasks.append('missing_marker')
        if restrictions:
            tasks.append('restricted_or_unknown')
        if len(source_tags) > 1:
            tasks.append('multiple_source_tags')
        if source_tags != flat_tags:
            tasks.append('layout_difference')
        results.append(dict(
            sample_id=sid, source_files=len(sources), source_tags=json.dumps(sorted(source_tags)),
            labeled_tags=flat['declarations'], source_tag_count=len(source_tags),
            missing_markers=len(missing), restricted_or_unknown=restrictions,
            explorer_license=bundle['explorer_license'],
            implementation_license=bundle['implementation_license'],
            missing_marker_hints=json.dumps(hints, sort_keys=True),
            review_items='|'.join(tasks) or 'check_notices_and_terms',
            redistribution='pending_review'))
    return results


def license_row(sid, kind, path, data):
    tags = sorted(set(t.strip().removesuffix('*/').strip() for t in re.findall(
        r'SPDX-License-Identifier:[ \t]*([^\r\n]*)', data.decode(errors='replace')) if t.strip()))
    status = 'missing' if not tags else 'present'
    if any(t.upper() in ('UNLICENSED', 'NONE', 'NOASSERTION') for t in tags):
        status = 'explicit_restriction_or_unknown'
    return dict(sample_id=sid, layout=kind, path=path, sha256=base.digest(data),
                notice_hint=notice_hint(data.decode(errors='replace')) if not tags else '',
                marker_status=status, declarations=json.dumps(tags, ensure_ascii=False),
                redistribution='pending_review')


def inventory(rows, licenses=None):
    index = base.keyed(base.table(ROOT / 'csv/index_all.csv'), 'sample_id')
    result = []
    for r in rows:
        sid = r['sample_id']
        folder = (ROOT / r['path']).parents[1]
        if licenses is not None:
            path = ROOT / r['path']
            licenses.append(license_row(sid, 'labeled', r['path'], path.read_bytes()))
        meta = base.read(folder / 'meta.json')
        compiler = base.read(folder / 'compiler.json')
        source = folder / 'source'
        files = {}
        markers = 0
        for p in sorted(source.rglob('*')):
            base.require(not p.is_symlink() and p.resolve().is_relative_to(ROOT), sid)
            if not p.is_file():
                continue
            data = p.read_bytes()
            if licenses is not None:
                licenses.append(license_row(sid, 'source', p.relative_to(ROOT).as_posix(), data))
            files[p.relative_to(source).as_posix()] = base.digest(data)
            markers += b'SPDX-License-Identifier:' in data
        n = len(files)
        declared = int(index[sid]['original_source_files'])
        base.require(meta['sample_id'] == sid and meta['original_source_files_copied'] == n
                     and meta['original_verified_source_files'] == declared
                     and r['original_available'] == bool(n), sid)
        impl = any('implementation' in Path(name).parts for name in files)
        base.require(impl == ('implementation' in compiler), sid)
        result.append(dict(sample_id=sid, reported_files=declared, packaged_files=n,
                           implementation_present=impl, spdx_marker_files=markers,
                           explorer_license=compiler.get('LicenseType', ''),
                           implementation_license=compiler.get('implementation', {}).get('LicenseType', ''),
                           source_tree_sha256=base.digest(base.encode(files)) if n else '',
                           meta_sha256=base.digest((folder / 'meta.json').read_bytes()),
                           compiler_sha256=base.digest((folder / 'compiler.json').read_bytes()),
                           redistribution='pending_review'))
    return result


def coverage(rows):
    """Count each sample once. Matching category names do not confer approval."""
    base.keyed(rows, 'sample_id')
    groups = defaultdict(list)
    for row in rows:
        if row['statements']:
            base.require(row['static_ready'] and row['category'], row['sample_id'])
            matches = all(t['category'] == row['category'] for t in row['statements'])
            group = 'statement_match' if matches else 'statement_conflict'
        elif row['static_ready']:
            group = 'static_without_05'
        elif row['category']:
            group = 'categorized_without_01'
        else:
            group = 'uncategorized'
        groups[group].append(row)

    def counts(name, members):
        scopes = Counter(r['scope'] for r in members)
        base.require(set(scopes) <= {'single_contract', 'multi_contract', 'unresolved'}, name)
        return dict(group=name, ids=len(members), single=scopes['single_contract'],
                    multi=scopes['multi_contract'], unresolved=scopes['unresolved'],
                    baseline=sum(r['baseline'] for r in members),
                    compile_pass=sum(r['compile_pass'] for r in members),
                    notion_url=sum(bool(r['notion_url']) for r in members),
                    formally_confirmed=sum(r['formally_confirmed'] for r in members))

    return [counts(name, groups[name]) for name in (
        'statement_match', 'statement_conflict', 'static_without_05',
        'categorized_without_01', 'uncategorized')]


def build(doc, inputs):
    base.require(inputs['sha256'][V2] == doc['upstream_sha256'][V2], 'Wrong v2 dataset')
    base.require(inputs['sha256'][ROUND] == doc['upstream_sha256'][ROUND], 'Wrong round')
    rows = doc['records']
    static = base.keyed(base.read(ROOT / 'labels/01_verified_static.json')['entries'], 'sample_id')
    queue, decisions = reconcile(rows, inputs['records'], static)
    enriched = enrich(rows, inputs['records'], static)
    receipt = build_receipt.verify()
    licenses = []
    bundles = inventory(rows, licenses)
    base.keyed(licenses, 'path')
    notices = package_notices(licenses, bundles)
    for r in enriched:
        r['build_layout'] = ('implementation' if r['sample_id'] == receipt['exception_id']
                             else 'labeled')
    changed = [q for q in queue if q['reassess_after_compile']]
    archived = list(inputs['records'].values())
    stats = dict(archive_metadata=dict(
        bundle_categories=sum(bool(e['bundle_categories']) for e in archived),
        multiple_bundle_categories=sum(len(e['bundle_categories']) > 1 for e in archived),
        notion_category_codes=sum(bool(e['notion_category_codes']) for e in archived),
        notion_codes_without_catalog=sum(bool(e['notion_category_codes']) and
                                         not e['round1_category'] for e in archived),
        v2_function_ids=sum(bool(e['v2_function_entries']) for e in archived),
        v2_statement_ids=sum(bool(e['v2_statement_entries']) for e in archived),
        v2_function_entries=sum(e['v2_function_entries'] for e in archived),
        v2_statement_entries=sum(e['v2_statement_entries'] for e in archived)),
                 any_layout_pass=receipt['any_layout_pass'],
                 missing_marker_hints=Counter(f['notice_hint'] for f in licenses
                                              if f['marker_status'] == 'missing'),
                 packages_multiple_source_tags=sum(b['source_tag_count'] > 1 for b in notices),
                 packages_layout_difference=sum('layout_difference' in b['review_items']
                                                for b in notices),
                 license_inventory={kind: Counter(x['marker_status'] for x in licenses
                                                   if x['layout'] == kind)
                                    for kind in ('source', 'labeled')},
                 category_status=Counter(r['category_status'] for r in enriched),
                 metadata_overrides=len(decisions),
                 notion_records_with_github_link=sum(bool(r['notion_link_count']) for r in enriched),
                 queue_ids=len(queue), conflicts=len(decisions),
                 scope_reasons=Counter(q['scope_evidence'] for q in queue
                                       if q['scope_evidence'] in TASK),
                 reassessed=len(changed),
                 remaining_gap_counts=Counter(g for q in changed
                                              for g in q['remaining_gaps'].split('|') if g),
                 reassessed_with_remaining_gaps=sum(bool(q['remaining_gaps']) for q in changed),
                 reported_files=sum(b['reported_files'] for b in bundles),
                 packaged_files=sum(b['packaged_files'] for b in bundles),
                 missing_bundles=sum(not b['packaged_files'] for b in bundles),
                 implementation_bundles=sum(b['implementation_present'] for b in bundles),
                 bundles_missing_markers=sum(b['spdx_marker_files'] < b['packaged_files']
                                             for b in bundles),
                 bundles_matching_report=sum(b['reported_files'] == b['packaged_files']
                                             for b in bundles),
                 spdx_marker_files=sum(b['spdx_marker_files'] for b in bundles))
    outputs = {'license_packages.csv': base.csv_bytes(notices),
               'license_inventory.csv': base.csv_bytes(licenses),
               'contracts_enriched.csv': base.csv_bytes(enriched),
               'coverage.csv': base.csv_bytes(coverage(rows)),
               INPUT: base.encode(inputs), 'review_queue.csv': base.csv_bytes(queue),
               'category_review.csv': base.csv_bytes(decisions),
               'source_inventory.csv': base.csv_bytes(bundles),
               'review_summary.json': base.encode(stats)}
    hashes = {name: base.digest(data) for name, data in outputs.items()}
    hashes['build_receipt.json'] = base.digest(build_receipt.RECEIPT.read_bytes())
    hashes['manifest.json'] = base.digest((OUT / 'manifest.json').read_bytes())
    outputs['review_manifest.json'] = base.encode(hashes)
    return outputs, stats


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--upstream', type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--write', action='store_true')
    mode.add_argument('--check', action='store_true')
    args = parser.parse_args()
    if args.write and not args.upstream:
        parser.error('--write requires --upstream')
    if args.upstream:
        restore_packages.restore(args.upstream)
    doc = base.snapshot(args.upstream) if args.upstream else base.read(base.CAT)
    base.validate(doc)
    base.require(base.encode(doc) == base.CAT.read_bytes(), 'Stale catalog')
    for name, data in base.export(doc)[0].items():
        base.require((ROOT / name).read_bytes() == data, name)
    inputs = extract(args.upstream, doc) if args.upstream else base.read(OUT / INPUT)
    outputs, stats = build(doc, inputs)
    for name, data in outputs.items():
        if args.write:
            (OUT / name).write_bytes(data)
        else:
            base.require((OUT / name).read_bytes() == data, name)
    print(base.encode(stats).decode(), end='')


if __name__ == '__main__':
    main()
