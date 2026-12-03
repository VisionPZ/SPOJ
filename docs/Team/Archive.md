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
