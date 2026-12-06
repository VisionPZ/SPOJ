# ARCHIVE - accepted results

Owner: CEO. Appended automatically when a task passes independent review. The
team's evidence ledger: what shipped, by whom, verified how, at which revision.

Related: [Project](Project.md) · [Plan](Plan.md) · [Board](Board.md) · [Architecture](Architecture.md) · [Decisions](Decisions.md) · [Research](Research.md) · [Design](Design.md) · [Risks](Risks.md) · [Costs](Costs.md) · [Release](Release.md)

Gate order: owner self-check -> Reviewer verdict -> entry below.

## T-0051 · Rewrite spoj SKILL.md to v17: Hard Test Suite, failure taxonomy from 939 submissions, fail-closed pre-submit gate  (developer)
- date: 2026-12-03
- priority: P0
- owner: developer role (work by: developer)
- reviewer: Reviewer
- task / issue: -
- area: -
- self-check: [pass] Read v17 end to end. New Hard Test Suite (12 classes), Failure Taxonomy (939 submissions), Pre-Submission Gate (bin/pre_submit.sh + .spoj/gate artifact). Steps 8-10 and 20-21 rewritten; pitfalls 9 and verification 21-27 added; version 17. | test: grep -c '^## Hard Test Suite' skills/spoj/SKILL.md -> 1; grep -c 'pre_submit.sh' -> 8; class rows -> 12; grep 12_numeric docs/Team/Research.md -> 1 | preflight: PF-19cd185139d4 @- (8 checks, 0 failed)
- author evidence: 
- reviewer evidence: git show --stat 98b020bd -> 12 files/1087 insertions incl skills/spoj/SKILL.md (148 lines); grep -c '^## Hard Test Suite' skills/spoj/SKILL.md -> 1; grep -c pre_submit.sh -> 8; class rows -> 12; grep -c 12_numeric docs/Team/Research.md -> 1; sha256sum 4 installed copies -> all 2fa261dfb64a32346206f3b3e465961976d164bdefb5ee122c0e3c3a292e5482 (equal); grep -c 1_sample on 4 docs -> 0 (no stale naming) @98b020bd | artifacts: .pi/Teamwork/Teams/SPOJ/Agents/CEO/Artifacts/gate_matrix.txt:0a7c8436fbb62965:230
- findings history: 
- branch / merge: - / pending

## T-0052 · Add bin/spoj_hardcases.py and upgrade templates/spoj/gen.py to emit 10+ hard case classes plus in/MANIFEST.tsv  (developer)
- date: 2026-12-03
- priority: P0
- owner: developer role (work by: developer)
- reviewer: Reviewer
- task / issue: -
- area: -
- self-check: [pass] Read the suite library and the A+B template. Suite owns 12 classes, manifest TSV+JSON, duplicate-input refusal, coverage check and 64 MB cap; template demo exercises every builder. | test: cd /tmp/opencode/hcdemo/cat/TEMPLATE && python3 gen.py && python3 bin/hardcase_audit.py . -> 52 cases across 12 classes; manifest classes=12 cases=52 unique=52; manifest OK; exit 0 | artifacts: .pi/Teamwork/Teams/SPOJ/Agents/CEO/Artifacts/TEMPLATE_MANIFEST.json:0f3a5f78a14b75ce:18062 | preflight: PF-19cd185139d4 @- (8 checks, 0 failed)
- author evidence: 
- reviewer evidence: git show --stat 98b020bd -> skills/spoj/tools/spoj_hardcases.py (253 lines) + skills/spoj/templates/gen.py (109 lines) tracked; python3 -c 'import spoj_hardcases' -> CASE_CLASSES=12, REQUIRED=12; cd /tmp/opencode/hcdemo/cat/TEMPLATE && python3 gen.py -> '52 cases across 12 classes' exit 0; python3 bin/hardcase_audit.py . -> 'manifest classes=12 cases=52 unique=52 in=4350315B out=2193318B', 'manifest OK' exit 0; BADWA pre_submit -> exit 1 passed=false classes=12 cases=52 @98b020bd | artifacts: .pi/Teamwork/Teams/SPOJ/Agents/CEO/Artifacts/gate_matrix.txt:0a7c8436fbb62965:230
- findings history: 
- branch / merge: - / pending

## T-0053 · Add bin/pre_submit.sh, bin/hardcase_audit.py and harden templates/spoj/test.sh (60% safety factor, manifest gate, per-class report)  (developer)
- date: 2026-12-03
- priority: P0
- owner: developer role (work by: developer)
- reviewer: Reviewer
- task / issue: -
- area: -
- self-check: [pass] Read pre_submit.sh, hardcase_audit.py and the hardened test.sh. Gate checks README shape, comments, source cap, language table, manifest and test.sh; writes a source-hash-bound artifact and exits non-zero on every refusal path. | test: pre_submit matrix -> TEMPLATE exit 0; BADWA/BADTLE/BADRE/BADMAN/BADBIG/BADCLS exit 1; ACFRAC --legacy exit 0; # unexpected accepts: 0 | artifacts: .pi/Teamwork/Teams/SPOJ/Agents/CEO/Artifacts/gate_matrix.txt:4899c832156b5e71:329 | preflight: PF-19cd185139d4 @- (8 checks, 0 failed)
- author evidence: 
- reviewer evidence: git show --stat 98b020bd -> skills/spoj/tools/{pre_submit.sh 132, hardcase_audit.py 41} + skills/spoj/templates/test.sh (114) tracked, bin/ and templates/spoj/ are symlinks (readlink -> ../skills/spoj/...) so no duplicate source; bin/pre_submit.sh ACFRAC --legacy -> gate PASS exit 0, .spoj/gate/ACFRAC.json passed=true test_exit=0; bin/pre_submit.sh BADWA --dir /tmp/opencode/hcdemo/cat/BADWA -> FAIL 01_sample_sample, gate FAIL, exit 1, BADWA.json passed=false test_exit=1; template SAFETY=60 at test.sh:7, hardcase_audit call at test.sh:20 @98b020bd | artifacts: .pi/Teamwork/Teams/SPOJ/Agents/CEO/Artifacts/gate_matrix.txt:0a7c8436fbb62965:230
- findings history: 
- branch / merge: - / pending
