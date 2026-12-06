Notion-Taxonomy Proposed Ground Truth (2026-12-06)
==================================================

- Profile: notion-primary-vuln-v1 (1 primary vulnerability label per case from Notion Type/Root cause; domain tags stripped from category and preserved in notion_type_raw).
- Baseline commit: b81fcc10e3f701aad15f717969d294e0df536444 (review/dataset-bundles-2026-12-05).
- Total reviewed dispositions: 265 -> 160 proposed (328 statement positions), 105 non-exported, including 43 hold_compile.
- Status counts: {"excluded_duplicate_incident": 16, "excluded_duplicate_source": 3, "hold_binding": 9, "hold_compile": 43, "hold_scope": 11, "hold_taxonomy": 3, "proposed": 160, "reject_code_contradicts_notion": 2, "reject_offchain_key_compromise": 2, "reject_patched_source": 5, "reject_proxy_stub": 2, "reject_wrong_target": 9}
- 19 current and 10 selected legacy historical relations validated offline (28 distinct proposed IDs; Rico overlaps). Raw relation responses are retained; large runtime code and the Orion receipt are summaries, not compiled-runtime equality proofs. Legacy Rico evidence additionally covers flash selector routing.
- Label origins: {"notion_root_cause_fallback_domain_only_type": 1, "notion_type": 61, "notion_type_or_root_cause": 66, "poc_readme_no_notion_page": 32}. PoC/README fallback is explicitly labeled when Notion content is unavailable.
- Imported audit records are retained under imported_audits/. All 265 case IDs are preserved; excluded duplicate/secondary contracts are not safe/negative labels.
- Scope excludes the 41 raw/no-GT IDs and 7 old/reference IDs. This extends the prior 70-case Notion profile, not the narrower 47-case DASP proposals.
- Baseline files final.json (33), ground_truth_body_only.json (33), ground_truth_with_declarations.json (55), ground_truth_proposed_36.json (36), ground_truth_expansion_proposed.json (11), .sol files, and manifest.json are UNTOUCHED.
- human_approved=false, compile_rerun=false, exploit_replayed=false, promotion_performed=false.
