"""Render the second static review. No compiler, RPC, PoC execution or approval writes."""
import argparse
from collections import Counter, defaultdict
from copy import deepcopy
import io
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_manual_gt_review import load, sha, encoded, csv_bytes, workbook_bytes
from solidity_locations import parse, function_at

BASE = Path('report/manual_gt_round2_2026-12-09')
FIRST = Path('report/manual_gt_2026-12-09')
AUDIT = Path('report/evidence_chain_2026-12-09/audit.json')
SNAP = Path('report/evidence_expansion_2026-12-06/inputs.json.gz')
BLOCKERS = {
    'component_package': 'Thiếu package component/consumer và call edges',
    'compile_evidence': 'Thiếu compile pass hoặc có compile failure',
    'notion_documentation': 'Thiếu Notion, locator hoặc link PoC',
    'historical_binding': 'Chưa chốt historical source/implementation/upgrade binding',
    'target_version_or_claim': 'Sai/chưa chốt target, version hoặc claim bị phản chứng',
    'semantic_boundary': 'Chưa chốt invariant, quyền hoặc full accounting trace',
    'notion_wrong_target': 'Notion mô tả contract/hàm khác',
}
FIXTURE_METHODS = {'store', 'etch', 'mockCall', 'mockCallRevert', 'prank', 'startPrank',
                   'warp', 'roll', 'rollFork', 'deal', 'sign', 'setNonce', 'assume'}


def fixture_calls(text):
    # Solidity tokenizer omits comments and treats string literals as tokens.
    ts = parse(text)['tokens']
    result = []
    for i in range(len(ts)-3):
        if ts[i][0] in {'vm', 'cheat', 'cheats', 'hevm'} and ts[i+1][0] == '.' and ts[i+2][0] in FIXTURE_METHODS and ts[i+3][0] == '(':
            result.append({'method': ts[i+2][0], 'line': ts[i][1], 'kind': 'cheatcode'})
        elif ts[i][0] == 'deal' and ts[i+1][0] == '(' and (i == 0 or ts[i-1][0] not in {'.', 'function'}):
            result.append({'method': 'deal_helper', 'line': ts[i][1], 'kind': 'fixture_helper'})
    return result


def grid(rows, key):
    groups = defaultdict(list)
    for r in rows:
        groups[str(r[key])].append(r)
    return [{'group': k, 'total': len(v),
             'static_ready': sum(x['static_package_ready'] for x in v),
             'not_ready': sum(not x['static_package_ready'] for x in v),
             'source_claim_supported': sum(x['source_claim_status'] == 'supported_conditional' for x in v),
             'saved_compile_passed': sum(x['saved_compile_passed'] for x in v),
             'notion_present': sum(x['notion_present'] for x in v)}
            for k, v in sorted(groups.items())]


def md_table(rows, fields):
    def cell(v):
        return str(v).replace('|', '\\|').replace('\n', ' ')
    return '\n'.join(['| ' + ' | '.join(fields) + ' |',
                      '| ' + ' | '.join('---' for _ in fields) + ' |'] +
                     ['| ' + ' | '.join(cell(r.get(k, '')) for k in fields) + ' |' for r in rows])


def build(root):
    d = load(root/BASE/'decisions.json')
    for p, h in d['locked_inputs_sha256'].items():
        if sha((root/p).read_bytes()) != h:
            raise ValueError('Reviewed input changed: ' + p)
    old = load(root/FIRST/'review.json')['cases']
    audit = load(root/AUDIT)['cases']
    snap = load(root/SNAP)
    records = d['records']
    if [r['n'] for r in records] != list(range(1, 266)):
        raise ValueError('Need exactly one ordered second-pass decision per ID')
    rows = []; function_checks = []; cache = {}; fixtures = []; details = []
    for dec, r, a in zip(records, old, audit):
        if r['sample_id'] != a['sample_id'] or r['n'] != dec['n']:
            raise ValueError('ID/order mismatch')
        raw = (root/r['source_path']).read_bytes()
        if sha(raw) != r['source_sha256']:
            raise ValueError('Source changed: ' + r['sample_id'])
        key = r['source_sha256']
        if key not in cache:
            cache[key] = parse(raw.decode())
        parsed = cache[key]
        poc = snap['pocs'][r['poc']['path']]['text']
        if sha(poc.encode()) != r['poc']['sha256']:
            raise ValueError('PoC changed: ' + r['sample_id'])
        calls = fixture_calls(poc)
        methods = sorted({x['method'] for x in calls})
        fixture_note = ('Có fixture helper; xem điều kiện trong notes, không tự xem đây là exploit đã chạy.' if calls else
                        'Không phát hiện các method trong danh sách scanner; không chứng minh không có mọi thao tác fixture.')
        if dec['n'] == 150:
            fixture_note = 'Synthetic victim balance/approval; alert/demo. LP/refund về victim; chưa chứng minh historical drain.'
        elif dec['n'] == 194:
            fixture_note = 'vm.deal cấp 5 ETH cho target và warp cố định timestamp; funding/entropy historical chưa được xác minh.'
        fixtures.append({'n': dec['n'], 'project': r['project'], 'static_package_ready': dec['static_package_ready'],
                         'poc_path': r['poc']['path'], 'poc_sha256': r['poc']['sha256'],
                         'methods': methods, 'calls': calls, 'interpretation': fixture_note})
        if dec['n'] == 97:
            notion_poc = 'reviewer_resolved_DPC_date_anchor'
        elif not a['notion_snapshot_present']:
            notion_poc = 'no_notion_snapshot'
        elif a['notion_poc_link_resolved_in_cached_evidence']:
            notion_poc = 'resolved_in_retained_audit'
        elif not a['notion_github_poc_links']:
            notion_poc = 'no_poc_link_in_notion'
        else:
            notion_poc = 'unresolved_link'
        source_marks = sorted(set(r['source_lines'] + dec['extra_source_evidence_lines']))
        source_evidence = []
        for n in source_marks:
            if not 1 <= n <= len(parsed['lines']):
                raise ValueError('Invalid source evidence line')
            source_evidence.append({'line': n, 'text': parsed['lines'][n-1]})
        if dec['source_claim_status'] == 'supported_conditional':
            seeds = r.get('gt_evidence_lines', []) or r['source_lines']
            fs = {}
            for line in seeds + dec['extra_source_evidence_lines']:
                fn = function_at(parsed, line)
                if fn:
                    fs[fn['start_line']] = fn
            function_checks.append({'n': dec['n'], 'sample_id': r['sample_id'], 'source_path': r['source_path'],
                                    'source_sha256': key, 'claim_context_functions': list(fs.values()),
                                    'review_note': dec['round2_note'], 'scope': 'claim-specific context, not whole-contract audit'})
        ready = dec['static_package_ready']
        if ready:
            if dec['source_claim_status'] != 'supported_conditional' or not all([
                a['notion_snapshot_present'], a['saved_compile_passed'], a['source_hash_integrity'],
                a['poc_live_blob_equals_saved'], a['notion_location_level'] != 'unspecified',
                notion_poc in {'resolved_in_retained_audit', 'reviewer_resolved_DPC_date_anchor'},
                not a['poc_source_binding_scope'].startswith('unresolved'), r['reviewed_locations']]):
                raise ValueError('Ready decision lacks required retained evidence')
        if dec['status_change_from_round1'] != (ready != r['static_dataset_eligible']):
            raise ValueError('Wrong transition flag')
        if ready == bool(dec['primary_blocker']):
            raise ValueError('Need one primary blocker only on held IDs')
        component_gap = dec['primary_blocker'] == 'component_package' or dec['n'] in {187, 189}
        gaps = []
        if not a['notion_snapshot_present']: gaps.append('missing_notion')
        if a['notion_snapshot_present'] and a['notion_location_level'] == 'unspecified': gaps.append('notion_without_explicit_locator')
        if a['notion_snapshot_present'] and not a['notion_github_poc_links']: gaps.append('notion_without_poc_link')
        if not a['saved_compile_passed']: gaps.append('no_saved_compile_pass')
        if a['poc_source_binding_scope'].startswith('unresolved'): gaps.append('unresolved_historical_binding_in_audit')
        if component_gap: gaps.append('recorded_component_consumer_gap')
        if dec['source_claim_status'] == 'unresolved': gaps.append('unresolved_source_claim')
        if dec['source_claim_status'] == 'supplied_claim_defeated': gaps.append('supplied_claim_defeated')
        if dec['primary_blocker'] == 'notion_wrong_target': gaps.append('wrong_notion_target')
        row = {'n': dec['n'], 'project': r['project'], 'sample_id': r['sample_id'], 'cohort': a['bucket'],
               'chain': a['chain'], 'id_address': r['id_address'], 'source_address': r['source_address'],
               'static_package_ready': ready, 'source_claim_status': dec['source_claim_status'],
               'primary_blocker': dec['primary_blocker'] or '', 'overlapping_gaps': gaps,
               'round1_ready': r['static_dataset_eligible'], 'status_changed': dec['status_change_from_round1'],
               'reason': dec['semantic_reason_override'] or r['reason'], 'round2_note': dec['round2_note'],
               'preconditions': r['preconditions'], 'next_action': r.get('next') or BLOCKERS.get(dec['primary_blocker'], 'Independent review theo policy; không tự promote.'),
               'source_path': r['source_path'], 'source_sha256': key, 'source_hash_ok': True,
               'source_file_layout': a['source_layout'], 'verified_source_files': a['verified_source_file_count'],
               'contract_definitions': a['contract_definition_count'], 'deployment_assessment_retained': a['architecture'],
               'logic_scope_retained': a['logic_scope'], 'logic_scope_origin': a['logic_scope_origin'],
               'static_component_case': 'THB_NFT_wallet_graph' if dec['n'] in {69, 92} else '',
               'recorded_component_consumer_gap': component_gap,
               'notion_present': a['notion_snapshot_present'], 'notion_url': r['notion_url'] or '',
               'notion_location_level': a['notion_location_level'], 'notion_mapping_status': a['mapping_status'],
               'notion_image_blocks': a['notion_image_block_count'], 'notion_images_inspected': False,
               'notion_poc_status': notion_poc, 'notion_github_poc_links': a['notion_github_poc_links'],
               'poc_path': r['poc']['path'], 'poc_url': r['poc']['url'], 'poc_sha256': r['poc']['sha256'],
               'poc_retained_blob_match': a['poc_live_blob_equals_saved'], 'poc_checked_at': a['poc_live_checked_at'],
               'binding_scope': r['source_binding_scope'], 'runtime_source_equality_reverified': False,
               'saved_compile_passed': a['saved_compile_passed'],
               'compiler_version': a['saved_compile_record'].get('compiler_version', ''),
               'case_id': r['case_id'], 'case_kind': r.get('case_kind', 'reported_incident_poc'),
               'in_final33': a['in_final33'], 'in_pr2_proposal36': a['in_pr2_proposal36'],
               'in_pr4_proposal160': a['current_pr4_disposition'] == 'proposed',
               'category': r['reviewed_category'] or '', 'source_evidence_lines': source_marks,
               'gt_function_or_modifier_locations': len(r['reviewed_locations']) if ready else 0,
               'statement_gt_approved_in_round2': False, 'fixture_methods': methods, 'fixture_note': fixture_note,
               'review_depth': dec['review_depth'], 'formal_confirmed': False,
               'independent_review_completed': False, 'human_approved': False, 'runtime_replayed': False}
        rows.append(row)
        details.append({'n': dec['n'], 'sample_id': r['sample_id'], 'decision': dec,
                        'source_evidence': source_evidence, 'poc': r['poc'],
                        'first_pass_pointer': {'path': str(FIRST/'review.json'), 'json_pointer': f'/cases/{dec["n"]-1}'},
                        'audit_pointer': {'path': str(AUDIT), 'json_pointer': f'/cases/{dec["n"]-1}'}})
    gt = deepcopy(load(root/FIRST/'reviewed_function_gt.json'))
    ready_ids = {r['sample_id'] for r in rows if r['static_package_ready']}
    gt['contracts'] = [c for c in gt['contracts'] if c['sample_id'] in ready_ids]
    if {c['sample_id'] for c in gt['contracts']} != ready_ids:
        raise ValueError('A new ready source requires authored GT, not automatic propagation')
    gt['profile'] = d['profile']
    gt['second_pass_scope'] = 'Same reviewer static reconfirmation, not independent or statement-level approval'
    ready = [r for r in rows if r['static_package_ready']]; held = [r for r in rows if not r['static_package_ready']]
    metrics = []
    def metric(key, value, denominator, meaning):
        metrics.append({'metric': key, 'count': value, 'denominator': denominator, 'meaning': meaning})
    metric('total_source_ids', len(rows), 265, 'Đơn vị ID source, không phải số vụ độc lập')
    metric('static_package_ready', len(ready), 265, 'Hồ sơ GT tĩnh cấp hàm đề xuất, điều kiện đã ghi')
    metric('not_ready', len(held), 265, 'Có đúng một primary blocker; các gap khác chồng lấp')
    for state, count in Counter(r['source_claim_status'] for r in rows).items():
        metric('source_claim_'+state, count, 265, 'Kết luận chỉ áp supplied claim, không phải audit toàn contract')
    metric('supported_claim_but_incomplete', sum(r['source_claim_status']=='supported_conditional' for r in held), 265, 'Source hỗ trợ nhưng chain evidence chưa đủ')
    metric('ready_reported_incident_context', sum(r['case_kind']=='reported_incident_poc' for r in ready), len(ready), 'Có reported incident context; historical replay chưa xác minh')
    metric('ready_alert_demo', sum(r['case_kind']=='alert_poc_demonstration' for r in ready), len(ready), 'LQDX có synthetic victim approval')
    metric('ready_provisional_poc_groups', len({r['case_id'] for r in ready}), len(ready), 'Chưa phải case identity được độc lập duyệt')
    metric('all_provisional_poc_groups', len({r['case_id'] for r in rows}), 265, 'PoC-path seed')
    metric('reviewed_findings', sum(len(c['findings']) for c in gt['contracts']), len(ready), 'Akutar/LPMine mỗi case hai findings')
    metric('function_or_modifier_locations', sum(len(c['locations']) for c in gt['contracts']), len(ready), 'Evidence lines không là statement labels')
    metric('function_locations', sum(l['level']=='function' for c in gt['contracts'] for l in c['locations']), None, 'Gồm constructor nếu được liệt kê; không đồng nghĩa entrypoint công khai')
    metric('modifier_locations', sum(l['level']=='modifier' for c in gt['contracts'] for l in c['locations']), None, 'Auctus setExchange')
    for key in ['source_hash_ok','notion_present','saved_compile_passed','poc_retained_blob_match']:
        metric(key, sum(r[key] for r in rows), 265, 'Bằng chứng snapshot, không mới chạy compiler hoặc live RPC')
    metric('notion_missing', sum(not r['notion_present'] for r in rows), 265, 'Không nhận không tồn tại trên Notion hiện tại')
    metric('notion_explicit_locator', sum(r['notion_location_level']!='unspecified' for r in rows), 265, '183 ID: 134 function,46 statement,3 mixed; code match không chứng minh root')
    metric('notion_present_no_explicit_locator', sum(r['notion_present'] and r['notion_location_level']=='unspecified' for r in rows), 200, 'Chỉ text/code retained; chưa đọc ảnh')
    metric('notion_poc_retained_resolved', sum(r['notion_poc_status']=='resolved_in_retained_audit' for r in rows), 200, 'Không tính DPC anchor typo')
    metric('notion_poc_reviewer_resolved', sum(r['notion_poc_status']=='reviewer_resolved_DPC_date_anchor' for r in rows), 200, 'DPC, giữ URL gốc và attribution correction')
    metric('notion_without_poc_link', sum(r['notion_poc_status']=='no_poc_link_in_notion' for r in rows), 200, '1inch Fusion V1 và SiloFinance')
    metric('notion_images_uninspected_ids', sum(r['notion_image_blocks']>0 for r in rows), 265, 'Không suy ảnh không chứa code')
    metric('single_file', sum(r['source_file_layout']=='single_file' for r in rows), 265, 'Đóng gói source, không phải số deploy')
    metric('multi_file', sum(r['source_file_layout']=='multi_file' for r in rows), 265, 'Đóng gói source, không phải lỗi bắt buộc multi-contract')
    metric('single_file_with_multiple_contract_definitions', sum(r['source_file_layout']=='single_file' and r['contract_definitions']>1 for r in rows), 107, 'Bao gồm flatten/base definitions')
    metric('recorded_component_consumer_gap', sum(r['recorded_component_consumer_gap'] for r in rows), 265, '48 primary component +187/189 còn dependent component; chồng lấp gap khác')
    metric('static_thb_graph_ids', sum(bool(r['static_component_case']) for r in rows), 265, 'Một graph NFT/Wallet gồm2 selected IDs, không approval độc lập')
    metric('fixture_methods_present_ids', sum(bool(r['fixture_methods']) for r in rows), 265, 'Token scan method list; không là kết luận pass/fail')
    metric('ready_fixture_methods_present_ids', sum(bool(r['fixture_methods']) for r in ready), len(ready), 'Funding/actor/time cần đọc cùng preconditions')
    for k in ['status_changed','formal_confirmed','independent_review_completed','human_approved','runtime_replayed','statement_gt_approved_in_round2']:
        metric(k, sum(r[k] for r in rows), 265, 'Không tự tạo approval hoặc chốt statement GT')
    for k in ['new_compilations','new_rpc_requests','new_exploit_executions','live_notion_reads']:
        metric(k, 0, None, 'Round2 chỉ dùng static/saved evidence')
    gap_counts = Counter(g for r in rows for g in r['overlapping_gaps'])
    gaps = [{'gap': k, 'count': v, 'overlap_allowed': True} for k,v in sorted(gap_counts.items())]
    blockers = [{'primary_blocker': k, 'label': BLOCKERS[k], 'count': sum(r['primary_blocker']==k for r in held),
                 'ids': [r['n'] for r in held if r['primary_blocker']==k]} for k in BLOCKERS]
    if sum(r['count'] for r in blockers) != len(held): raise ValueError('Primary blockers must partition held IDs')
    comparisons = []
    for label, key in [('Final33','in_final33'),('PR2 proposal36','in_pr2_proposal36'),('PR4 proposal160','in_pr4_proposal160')]:
        subset=[r for r in rows if r[key]]
        comparisons.append({'group': label, 'total':len(subset),'static_ready':sum(r['static_package_ready'] for r in subset),
                            'not_ready':sum(not r['static_package_ready'] for r in subset)})
    categories = []
    for k in sorted({r['category'] for r in ready}):
        categories.append({'category': k, 'source_ids_with_primary_category':sum(r['category']==k for r in ready),
                           'findings':sum(f['category']==k for c in gt['contracts'] for f in c['findings'])})
    transitions = [{'round1':a,'round2':b,'count':sum(r['round1_ready']==a and r['static_package_ready']==b for r in rows)} for a,b in [(True,True),(True,False),(False,True),(False,False)]]
    duplicates = []
    for key in ['source_sha256','case_id']:
        groups=defaultdict(list)
        for r in rows:groups[r[key]].append(r)
        for value,members in groups.items():
            if len(members)>1: duplicates.append({'group_by':key,'value':value,'count':len(members),'ids':[r['n'] for r in members],
                                                  'note':'Giữ identity; nhóm khi chia split. Source equality/PoC path không tự chứng minh case equality.'})
    fixtures_summary=[{'method':k,'all_ids':sum(k in r['fixture_methods'] for r in rows),'ready_ids':sum(k in r['fixture_methods'] for r in ready)}
                      for k in sorted({m for r in rows for m in r['fixture_methods']})]
    stats = {'metrics':metrics,'cohorts':grid(rows,'cohort'),'chains':grid(rows,'chain'),'primary_blockers':blockers,
             'overlapping_gaps':gaps,'comparisons':comparisons,'categories':categories,'transitions':transitions,
             'source_layout':grid(rows,'source_file_layout'),'logic_scope_retained':grid(rows,'logic_scope_retained'),
             'deployment_assessment_retained':grid(rows,'deployment_assessment_retained'),
             'binding_scope':grid(rows,'binding_scope'),'notion_mapping':grid(rows,'notion_mapping_status'),
             'fixture_methods':fixtures_summary,'duplicate_groups':duplicates}
    method = {k:v for k,v in d.items() if k not in {'records','locked_inputs_sha256'}}
    method['limitations']=['Round2 do một reviewer thực hiện, không phải reviewer độc lập hay human review.',
        '140 source claims được đọc lại context hàm;125 ID còn lại chốt theo decisive gaps/counterevidence, không claim full-source audit.',
        'Ready là checklist GT tĩnh đề xuất; trạng thái fork/approval/liquidity/verifier thường là điều kiện chưa replay.',
        'Compile pass giữ từ snapshot; không đồng nghĩa bytecode equality hoặc incident proof.',
        '153 single-target /26 multi-contract là retained logic assessment,86 còn lại chưa kết luận. Không đếm file thành deployed contracts.',
        '113 ready có reported incident context;1 LQDX là alert/demo. Không xác nhận113 incidents đã chứng minh runtime.',
        'Ảnh Notion57 IDs chưa đọc; Notion hiện tại chưa tải lại. Không tự xem thiếu text là ảnh không chứa code.',
        'Không có statement GT mới được duyệt, không negative labels, không split train/test mới.']
    outputs = {BASE/'review.json':encoded({'schema_version':1,'method':method,'cases':details}),
               BASE/'statistics.json':encoded(stats),BASE/'cases_265.csv':csv_bytes(rows),
               BASE/'ready_114.csv':csv_bytes(ready),BASE/'not_ready_151.csv':csv_bytes(held),
               BASE/'metrics.csv':csv_bytes(metrics),BASE/'primary_blockers.csv':csv_bytes(blockers),
               BASE/'fixture_review.json':encoded({'method':'Token scan of saved PoC, no execution. Methods can be setup, funding, actor selection or injected assumptions; read per-case note.','cases':fixtures}),
               BASE/'function_context_checks.json':encoded({'scope':'Claim-specific source context references, not newly approved GT statements','cases':function_checks})}
    rb=outputs[BASE/'review.json']
    for c in gt['contracts']:
        n=next(r['n'] for r in rows if r['sample_id']==c['sample_id'])
        c['round2_review_evidence']={'path':str(BASE/'review.json'),'sha256':sha(rb),'json_pointer':f'/cases/{n-1}'}
    outputs[BASE/'ready_function_gt.json']=encoded(gt)
    corrections=[{'n':r['n'],'project':r['project'],'type':'semantic_explanation_correction' if r['n']==122 else 'fixture_assumption_clarification',
                  'status_changed':False,'note':r['round2_note']} for r in rows if r['n'] in {122,194}]
    sheets=[('Read_first',metrics),('All_265',rows),('Ready_114',ready),('Not_ready_151',held),('Cohorts',stats['cohorts']),
            ('Chains',stats['chains']),('Primary_blockers',blockers),('Overlapping_gaps',gaps),('Old_sets',comparisons),
            ('Categories',categories),('Source_layout',stats['source_layout']),('Logic_scope_retained',stats['logic_scope_retained']),
            ('Deployment_retained',stats['deployment_assessment_retained']),('Binding_scope',stats['binding_scope']),
            ('Notion_mapping',stats['notion_mapping']),('Fixture_methods',fixtures_summary),('Duplicate_groups',duplicates),
            ('Round1_to_round2',transitions),('Corrections',corrections)]
    outputs[BASE/'statistics_265.xlsx']=workbook_bytes(sheets)
    metrics_map={x['metric']:x['count'] for x in metrics}
    header='''# Rà vòng hai — thống kê 265 ID source

**114/265 ID đủ checklist hồ sơ GT tĩnh đề xuất (43,02%);151 chưa đủ.** Không đổi số lượng so với vòng1. Có140 supplied source claims được hỗ trợ có điều kiện:114 đủ hồ sơ và26 còn thiếu evidence.120 claims unresolved;5 supplied claims bị phản chứng. **Formal confirmed vẫn0**, chờ review độc lập và receipt đúng policy. Đây không phải114 contract đã audit hoàn chỉnh hay đã chứng minh incident runtime.

Đọc [Excel19 sheet](statistics_265.xlsx), [bảng đủ265 ID](cases_265.csv), [114 ready](ready_114.csv), [151 pending](not_ready_151.csv). Mỗi dòng có chain/address, source/hash, Notion/location/mapping, PoC/blob/link, binding scope, compile snapshot, file/logic/deployment scope, category, điều kiện, gap, việc cần làm và ghi chú vòng2. [JSON chi tiết và evidence pointers](review.json) / [quyết định](decisions.json) / [manifest](manifest.json).

Vòng2 do một reviewer thực hiện, chưa có human/independent approval. Đọc lại265 quyết định/checklist/counterevidence; đọc source function context cho140 claims được hỗ trợ, cùng fixture controls và một số held cases quan trọng.125 cases còn lại có decisive gap đủ giữ pending; không nhận đã audit toàn bộ mỗi source. [Các function context đã kiểm](function_context_checks.json) chỉ là bằng chứng đọc, không phải statement GT. Source/Notion/PoC lấy từ snapshot đã khóa hash; không chạy exploit/compiler/RPC hoặc tải lại Notion.

## Tiêu chuẩn và đơn vị đếm

Ready theo profile `manual-static-evidence-v1-round2`: (1) có retained Notion với locator function/statement, (2) link GitHub PoC giải được, kể cả correction có attribution như DPC, (3) source/hash và saved exact-source compile pass, (4) source/PoC relation được đối chiếu ở scope ghi rõ, (5) supplied mechanism, controls, category, vị trí hàm và preconditions được source hỗ trợ, (6) root cục bộ hoặc static component graph đã đóng gói. Compile, tên hàm trùng hay địa chỉ xuất hiện đơn lẻ không đủ tự quyết định.

Direct literal binding yếu hơn historical runtime/source equality; receipt chỉ chứng minh hop/block được ghi. Các điều kiện allowance/state/liquidity còn được giữ có điều kiện, chưa gọi là đã verify runtime. **Hồ sơ ready114 là đầu vào để duyệt**, không bypass policy formal v2 yêu cầu independent review/approved preconditions/incident identity.5 claim bị phản chứng và151 pending đều **không** trở thành negative/safe examples.

Mẫu số265 là source IDs thuộc bundles01–03; có243 PoC-path groups tạm thời.114 ready thuộc112 groups; chưa chốt đây là112 vụ độc lập. GT view có116 findings và150 function/modifier locations (149 function/constructor +1 modifier). Dòng evidence không tự là scored statement. **0 statement GT được duyệt mới ở vòng2.**

## Theo bộ và chain
'''
    text=header+'\n'+md_table(stats['cohorts'],['group','total','static_ready','not_ready','source_claim_supported','notion_present','saved_compile_passed'])+'\n\n'+md_table(stats['chains'],['group','total','static_ready','not_ready'])
    text+='\n\n## Bộ cũ và thay đổi\n\n'+md_table(comparisons,['group','total','static_ready','not_ready'])+'\n\n'+md_table(transitions,['round1','round2','count'])
    text+='''

Final33 giữ nguyên;5 ID chưa đủ ở profile này:15 CAROLProtocol,76 PancakeBunny,153 Orion,162 Omni NFT,217 Rari. Những ID này cần joint accounting/component package. Proposal36/160 là view khác, không là lệnh thêm/xóa bộ33.

**Đính chính DxSale122:** lời giải thích vòng1 nói có timelock guard là quá mạnh. Source174–175 chỉ dùng `if` để đổi `locked`; không gate payout180 bằng thời gian. PoC61 gọi generated mapping getter `DXLOCKERLP`, log62 không chứng minh claim drain. Vẫn giữ supplied claim chưa được chứng minh; không suy toàn contract an toàn. Vòng2 không tạo finding độc lập ngoài scope claim hoặc payload mới. Bản vòng1 giữ byte nguyên để truy vết, sử dụng giải thích corrected ở vòng2.

**LQDX150:** giữ `alert_poc_demonstration`, fixture tự tạo victim balance/approval;LP/refund về victim.114 ready gồm113 hồ sơ có reported incident context +1 demo;113 không phải113 incident đã verified runtime. **LuckeyTiger194:** fixture cấp5 ETH cho target bằng `vm.deal` và warp timestamp; bổ sung giới hạn funding/entropy historical. Không coi actor prank hay funding helper tự động làm GT sai.

Source phụ BunnyMinterV2 và Rari Comptroller có trong excluded-reference ngoài265; đã kiểm path/hash và scope receipt. Bunny vẫn thiếu Vault historical/source-consumption package;Rari chưa bind Comptroller proxy trong fixture với source e16. Có file phụ không làm tăng ready hay mẫu số. Chi tiết ở `external_helpers` trong decisions/review JSON.

## 151 ID chưa đủ: một blocker chính mỗi ID

Đây là **phân việc review**, không phải151 ID chỉ có một lỗi evidence. Thứ tự ưu tiên được quyết định từng ID trong decisions, không tính từ keyword source. Xem `overlapping_gaps` để biết một mẫu có nhiều vấn đề.

'''+md_table(blockers,['label','count'])+'\n\nCác gap chồng lấp — **không cộng thành151**:\n\n'+md_table(gaps,['gap','count'])
    text+='\n\n## Chuỗi Notion → GitHub PoC → source\n\n'+md_table([m for m in metrics if m['metric'] in {'notion_present','notion_missing','notion_explicit_locator','notion_present_no_explicit_locator','notion_poc_retained_resolved','notion_poc_reviewer_resolved','notion_without_poc_link','notion_images_uninspected_ids','source_hash_ok','saved_compile_passed','poc_retained_blob_match'}],['metric','count','denominator','meaning'])
    text+='''

200 Notion snapshots có183 explicit locator (134 function,46 statement,3 mixed),17 chỉ narrative/text hiện giữ.65 còn lại không có snapshot gắn ID; không khẳng định trên Notion hiện tại không tồn tại.197 link được audit resolve +DPC1 correction =198/200;1inch Fusion/Silo2 không có link trong retained page.265 source hashes và265 PoC blob khớp snapshot tại commit DeFiHackLabs `def3b01fd63d10013dcb24da03d7ed64b19d199a`, thời điểm kiểm được ghi mỗi dòng; chưa tải mới vòng2.57 ID có ảnh chưa xem.

Saved compile:222 pass,42 thiếu compiler và1 Premia failure; không chạy compile mới.55 records cũ có schema khác167 records ghi result=passed; sử dụng normalized saved_compile_passed đã audit/hash-bind, không đếm result string thiếu thành fail.

Mapping text/code/selector được giữ riêng, **không phải số GT đã xác nhận**:

'''+md_table(stats['notion_mapping'],['group','total','static_ready','not_ready'])
    text+='\n\n## Single/multi phải tách ba trục\n\n'+md_table(stats['source_layout'],['group','total','static_ready','not_ready'])
    text+='''

107 single-file có103 file chứa nhiều contract definitions; chỉ4 có một definition.158 multi-file không đồng nghĩa158 lỗi multi-contract. Flattening/source dependencies không phải deployed-address graph.

Logic assessment giữ từ evidence gốc (chưa coi là topology chắc chắn cho toàn265):

'''+md_table(stats['logic_scope_retained'],['group','total','static_ready','not_ready'])
    text+='''

153 ID có root được assessment định vị ở một target;26 ID explicitly multi-contract;86 ID khác chưa chốt, gồm target/scope/component/privileged cases. Đây không phải153 single deployed contracts đã chứng nhận. Static THB graph có2 selected IDs69/92, nhưng mỗi ID giữ claim riêng; chưa có independent graph approval.50 ID có component/consumer gap ghi nhận (48 primary component +187/189 còn gap), có thể trùng Notion/compile/binding gaps.

Deployment và binding được xuất riêng để người review không gộp proxy/source với một deployment:

'''+md_table(stats['deployment_assessment_retained'],['group','total','static_ready','not_ready'])+'\n\n'+md_table(stats['binding_scope'],['group','total','static_ready','not_ready'])
    text+='\n\n## Category và fixture\n\n'+md_table(categories,['category','source_ids_with_primary_category','findings'])
    text+='\n\nCategory là profile nội bộ có version;không nhận tương thích DASP chỉ vì xuất SmartBugs JSON. Findings có116 vì split LPMine/Akutar; primary-source counts tổng114.\n\n'+md_table(fixtures_summary,['method','all_ids','ready_ids'])
    text+='''

Một ID có thể có nhiều methods; bảng này là token scan một danh sách hữu hạn, không là pass/fail hoặc bằng chứng replay. Xem [fixture notes từng ID](fixture_review.json) và preconditions trong CSV. Funding/time/actor setup khác injected victim consent/state; phải đọc context. Không phát hành train/test split: giữ cùng PoC, source clone và component family cùng phía; source equality không tự là duplicate incident.

## Dùng và kiểm lại

[ready_function_gt.json](ready_function_gt.json) giữ114 source-version IDs/116 findings/150 locations để review, có link/hash về round1 và round2. Nó không thay canonical v2, source, final33, GT nền hay approval receipts. [statistics.json](statistics.json) là số liệu máy đọc;Excel19 sheet thuận tiện lọc từng mẫu.

```sh
python3 -B _tools/build_round2_gt_report.py --check
```

Check xác nhận input/output hashes,coverage,range/line pointers,ready conditions,GT membership và số liệu từ quyết định đã viết. Nó không tự tìm lỗi hay xác nhận exploit. [validation_results.json](validation_results.json) ghi kiểm artifact thực chạy; kết quả49 unit tests cũ của PR không được nhận là đã chạy lại ở vòng2.
'''
    outputs[BASE/'README.md']=text.encode()
    catalog=['# Rà vòng2 —265 ID','', 'Ready là GT tĩnh đề xuất;không independent approval hay safe/negative labels. DxSale explanation đã đính chính; xem README.', '',
             '| # | Project | Ready | Claim | Blocker chính | Source/evidence lines | Ghi chú vòng2 |', '|---:|---|---|---|---|---|---|']
    for r in rows:
        catalog.append('| '+ ' | '.join(str(x).replace('|','\\|').replace('\n',' ') for x in [r['n'],r['project'],r['static_package_ready'],r['source_claim_status'],r['primary_blocker'],r['source_evidence_lines'],r['round2_note']])+' |')
    outputs[BASE/'CATALOG.md']=('\n'.join(catalog)+'\n').encode()
    manifest={'schema_version':1,'inputs_sha256':{**d['locked_inputs_sha256'],str(BASE/'decisions.json'):sha((root/BASE/'decisions.json').read_bytes()),
                   '_tools/build_round2_gt_report.py':sha(Path(__file__).read_bytes())},
              'outputs_sha256':{str(p):sha(b) for p,b in outputs.items()},'counts':metrics_map,
              'source_files_changed':False,'first_pass_changed':False,'canonical_v2_or_receipts_changed':False,'final33_changed':False}
    outputs[BASE/'manifest.json']=encoded(manifest)
    return outputs,metrics_map


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1])
    ap.add_argument('--check',action='store_true');args=ap.parse_args()
    outputs,counts=build(args.root)
    if args.check:
        from openpyxl import load_workbook
        for p,b in outputs.items():
            saved=(args.root/p).read_bytes()
            if p.suffix=='.xlsx':
                a=load_workbook(io.BytesIO(saved),read_only=True);c=load_workbook(io.BytesIO(b),read_only=True)
                if a.sheetnames!=c.sheetnames or any(list(a[s].values)!=list(c[s].values) for s in a.sheetnames):
                    raise ValueError('Workbook values changed')
            elif p.name=='manifest.json':
                want=json.loads(b);got=json.loads(saved);k=str(BASE/'statistics_265.xlsx')
                want['outputs_sha256'][k]=got['outputs_sha256'][k]
                if want!=got:raise ValueError('Manifest changed')
                for rel,h in got['outputs_sha256'].items():
                    if sha((args.root/rel).read_bytes())!=h:raise ValueError('Output hash changed: '+rel)
            elif saved!=b:raise ValueError('Generated output changed: '+str(p))
    else:
        for p,b in outputs.items():
            (args.root/p).parent.mkdir(parents=True,exist_ok=True);(args.root/p).write_bytes(b)
    print(json.dumps({'result':'passed','check_only':args.check,**counts},ensure_ascii=False))


if __name__=='__main__':
    main()
