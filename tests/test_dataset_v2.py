"""Release boundaries: unknown evidence, source identity, function GT and approval."""
import copy
import json
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'_tools'))
import build_dataset_v2 as builder
from solidity_locations import abi_selectors, function_at, keccak256, parse


class SourceLocationTests(unittest.TestCase):
    def test_ethereum_keccak_vectors_and_abi_tuple_selector(self):
        self.assertEqual(keccak256(b'').hex(),'c5d2460186f7233c927e7db2dcc703c0e500b653ca82273b7bfad8045d85a470')
        self.assertEqual(keccak256(b'transfer(address,uint256)').hex()[:8],'a9059cbb')
        self.assertEqual(keccak256(b'transferFrom(address,address,uint256)').hex()[:8],'23b872dd')
        abi=[{'type':'function','name':'aggregate','inputs':[{'type':'tuple[]','components':[
            {'type':'address'},{'type':'bytes'},{'type':'uint256'},{'type':'bool'}]}]}]
        self.assertEqual(abi_selectors(abi)['0xc9586258'][0]['signature'],'aggregate((address,bytes,uint256,bool)[])')

    def test_constructor_receive_and_legacy_fallback(self):
        text='contract C {\nconstructor() { uint a=1; }\nreceive() external payable { uint b=2; }\nfunction () external { uint c=3; }\n}'
        data=parse(text)
        self.assertEqual([function_at(data,n)['name'] for n in [2,3,4]],['constructor','receive','fallback'])

    def test_modifier_body_is_distinct_from_a_function_entrypoint(self):
        data=parse('contract C {\nmodifier setExchange(address e) {\n_exchange=e;\n_;\n}\n}')
        self.assertEqual(function_at(data,3)['kind'],'modifier')


class DatasetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.outputs,cls.manifest=builder.build(ROOT)
        cls.data=json.loads(cls.outputs[builder.BASE/'dataset.json'])
        cls.policy=builder.load(ROOT/builder.POLICY)

    def fixture(self,project='TSURU'):
        data=copy.deepcopy(self.data)
        c=next(c for c in data['contracts'] if c['project']==project)
        case=next(x for x in data['cases'] if x['case_id']==c['case_ids'][0])
        ids=set(case['contract_ids'])
        data['cases']=[case];data['contracts']=[x for x in data['contracts'] if x['contract_id'] in ids]
        data['findings']=[x for x in data['findings'] if x['contract_id'] in ids]
        data['assessments']=[x for x in data['assessments'] if x['contract_id'] in ids]
        refs=set(case['evidence_ids'])|{r for x in data['contracts']+data['findings'] for r in x['evidence_ids']}
        data['evidence']=[x for x in data['evidence'] if x['evidence_id'] in refs]
        return data

    def approve_fixture(self,data):
        for case in data['cases']:
            case['incident_identity_verified']=True
            case['case_review']={'reviewer':'Reviewer A','independent_reviewer':'Reviewer B',
                                 'case_id':case['case_id'],
                                 'evidence_notes':['Test-only attestation; never written to dataset inputs.'],
                                 'checks':{'incident_identity_verified':True}}
        cs={c['contract_id']:c for c in data['contracts']};cases={c['case_id']:c for c in data['cases']}
        for f in data['findings']:
            f['preconditions']='Attacker can invoke the specified entrypoint with adversarial inputs in the reviewed incident state.'
            f['preconditions_status']='explicitly_curated'
            f['context_sha256']=builder.context_hash(cases[f['case_id']],cs[f['contract_id']],self.policy)
            f['label_sha256']=builder.label_hash(f)
            f['review_status']='confirmed'
            f['review_receipt']={'finding_id':f['finding_id'],'label_sha256':f['label_sha256'],
                                  'reviewer':'Reviewer A','independent_reviewer':'Reviewer B',
                                  'evidence_ids':f['evidence_ids'],
                                  'checks':{k:True for k in self.policy['approval_checks']}}

    def test_all265_preserved_and_export_counts_do_not_double_count_findings(self):
        c=self.manifest['counts']
        self.assertEqual((c['cases'],c['contracts'],c['findings']),(243,265,161))
        self.assertEqual((c['statement_proposed_contracts'],c['statement_proposed_positions']),(160,328))
        self.assertEqual(c['function_proposed_contracts'],160)
        self.assertEqual(c['historical_baseline33'],33)
        self.assertEqual(c['confirmed_findings'],0)
        self.assertTrue(all(c['negative_label'] is None for c in self.data['contracts']))

    def test_gmx_components_are_not_removed_as_duplicates(self):
        cs=[c for c in self.data['contracts'] if c['project']=='GMX']
        self.assertEqual(len(cs),3)
        self.assertEqual(len({c['case_ids'][0] for c in cs}),1)
        case=next(x for x in self.data['cases'] if x['case_id']==cs[0]['case_ids'][0])
        self.assertFalse(case['component_package_complete'])

    def test_two_independent_akutar_mechanisms_keep_the_original_export(self):
        c=next(c for c in self.data['contracts'] if c['project']=='Akutar NFT')
        fs=[f for f in self.data['findings'] if f['contract_id']==c['contract_id']]
        self.assertEqual(len(fs),2)
        self.assertEqual([{l['start_line'] for l in f['locations']} for f in fs],[{602,603},{617}])

    def test_missing_notion_is_not_fabricated_as_statement_provenance(self):
        audit={c['sample_id']:c for c in builder.load(ROOT/builder.AUDIT/'audit.json')['cases']}
        cs={c['contract_id']:c for c in self.data['contracts']}
        for f in self.data['findings']:
            if not audit[cs[f['contract_id']]['sample_id']]['notion_snapshot_present']:
                self.assertTrue(all(l['origin']!='notion_code_mapping' for l in f['locations']))

    def test_unapproved_exports_are_empty_and_baseline_is_unchanged(self):
        self.assertEqual(json.loads(self.outputs[builder.BASE/'views/statement_confirmed.smartbugs.json']),[])
        self.assertEqual(builder.digest((ROOT/'dataset_bundles_2026-12-05/01_verified/final.json').read_bytes()),
                         '6973bf2975172ebd4a2b287cb47c42ba37a42fe90dae8d1fc8d79307972a25ac')

    def test_valid_independent_receipt_and_case_review_can_confirm(self):
        data=self.fixture();self.approve_fixture(data)
        builder.validate_dataset(ROOT,data,self.policy)
        cs={c['contract_id']:c for c in data['contracts']}
        self.assertEqual(len(builder.export_statements(data['findings'],cs,ROOT,confirmed=True)),1)

    def test_stale_or_incomplete_receipt_cannot_confirm(self):
        data=self.fixture();self.approve_fixture(data)
        data['findings'][0]['review_receipt']['label_sha256']='0'*64
        with self.assertRaisesRegex(ValueError,'stale approval'):builder.validate_dataset(ROOT,data,self.policy)
        data=self.fixture();self.approve_fixture(data)
        data['findings'][0]['review_receipt']['checks']['category_verified']=False
        with self.assertRaisesRegex(ValueError,'Incomplete approval'):builder.validate_dataset(ROOT,data,self.policy)

    def test_multicontract_confirmation_requires_component_package(self):
        data=self.fixture('CAROLProtocol');self.approve_fixture(data)
        with self.assertRaisesRegex(ValueError,'reviewed components'):builder.validate_dataset(ROOT,data,self.policy)

    def test_function_gt_is_valid_without_inventing_statement_labels(self):
        data=self.fixture();f=data['findings'][0];loc=f['locations'][0];fn=loc['function']
        loc['level']='function';loc['start_line']=fn['start_line'];loc['end_line']=fn['end_line']
        loc['code']=(ROOT/loc['path']).read_text().splitlines()[fn['start_line']-1]
        loc['origin']='manual_curation_proposal';f['locations']=[loc];f['label_sha256']=builder.label_hash(f)
        builder.validate_dataset(ROOT,data,self.policy)
        cs={c['contract_id']:c for c in data['contracts']}
        self.assertEqual(builder.export_statements(data['findings'],cs,ROOT),[])
        self.assertEqual(len(builder.export_functions(data['findings'],cs)),1)

    def test_header_cannot_be_smuggled_into_statement_gt(self):
        data=self.fixture();f=data['findings'][0];loc=f['locations'][0]
        loc['start_line']=loc['end_line']=loc['function']['start_line']
        loc['code']=(ROOT/loc['path']).read_text().splitlines()[loc['start_line']-1]
        f['label_sha256']=builder.label_hash(f)
        with self.assertRaisesRegex(ValueError,'function header'):builder.validate_dataset(ROOT,data,self.policy)

    def test_non_executable_line_cannot_be_a_statement_label(self):
        data=self.fixture();f=data['findings'][0];loc=f['locations'][0];fn=loc['function']
        lines=(ROOT/loc['path']).read_text().splitlines()
        n=next(n for n in range(fn['start_line']+1,fn['end_line']) if not lines[n-1].strip())
        loc['start_line']=loc['end_line']=n;loc['code']=lines[n-1];f['label_sha256']=builder.label_hash(f)
        with self.assertRaisesRegex(ValueError,'Invalid statement'):builder.validate_dataset(ROOT,data,self.policy)

    def test_held_findings_remain_visible_but_do_not_export_as_gt(self):
        data=self.fixture();f=data['findings'][0];f['review_status']='held'
        builder.validate_dataset(ROOT,data,self.policy)
        cs={c['contract_id']:c for c in data['contracts']}
        self.assertEqual(builder.export_statements(data['findings'],cs,ROOT),[])
        self.assertEqual(builder.export_functions(data['findings'],cs),[])

    def test_source_or_incident_context_changes_invalidate_the_label(self):
        data=self.fixture();data['contracts'][0]['source']['sha256']='0'*64
        with self.assertRaisesRegex(ValueError,'Source hash mismatch'):builder.validate_dataset(ROOT,data,self.policy)
        data=self.fixture();data['cases'][0]['scope']='multi_contract_candidate'
        with self.assertRaisesRegex(ValueError,'context changed'):builder.validate_dataset(ROOT,data,self.policy)

    def test_evidence_pointers_and_repository_containment_are_checked(self):
        data=self.fixture();e=next(x for x in data['evidence'] if x['json_pointer'] is not None)
        e['json_pointer']='/does_not_exist'
        with self.assertRaisesRegex(ValueError,'locator does not resolve'):builder.validate_dataset(ROOT,data,self.policy)
        with self.assertRaisesRegex(ValueError,'escapes repository'):builder.inside(ROOT,'../../../../etc/passwd')

    def test_audit_resolves_the_real_selector_against_verified_abi(self):
        audit=builder.load(ROOT/builder.AUDIT/'audit.json')['cases']
        c=next(c for c in audit if c['project']=='MulticallWithETH')
        self.assertIn('aggregate',c['matched_notion_functions'])
        self.assertEqual(c['mapping_status'],'function_mapping_in_target_or_base')


if __name__=='__main__':unittest.main()
