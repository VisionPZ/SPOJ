# DECISIONS

Owner: Architect for technical entries, CEO for governance, tribunal and red-line
entries. Append-only, newest last, binding. Every entry is traceable: it names who
decided, on what evidence, and what would falsify it.

Related: [Project](Project.md) · [Plan](Plan.md) · [Board](Board.md) · [Architecture](Architecture.md) · [Research](Research.md) · [Design](Design.md) · [Risks](Risks.md) · [Costs](Costs.md) · [Release](Release.md) · [Archive](Archive.md)

## D-0001 - <title>

- date: YYYY-MM-DD
- kind: technical | governance | redline | tribunal | scope | cost | process
- status: proposed | accepted | superseded | rejected
- deciders: <role or instance>
- decided by: <instance>
- task: <T-id>
- context: <the problem, one or two lines>
- options considered: <A - pro/con; B - pro/con>
- decision: <what>
- why: <the reasoning from evidence to conclusion>
- evidence: `<command or measurement> @<rev> -> <result>`
- falsified by: <the observation that would overturn this>
- consequences: <follow-ups, affected docs and lanes>

Record entries with `teamwork.py decision add --by <instance> ...` so they also
land in the tamper-evident ledger (`teamwork.py ledger verify`).

## D-20261203-CEO - Hard-case suite and fail-closed pre-submit gate for the spoj skill

- date: 2026-12-03
- kind: technical
- status: accepted
- deciders: CEO (ceo)
- decided by: CEO
- task: -
- context: -
- options considered: -
- decision: Every new SPOJ kit must emit the 12 mandatory case classes through bin/spoj_hardcases.py, keep a complete in/MANIFEST.json, pass bin/pre_submit.sh with a 60% time margin, and carry a .spoj/gate/CODE.json artifact bound to the source hash before submission.
- why: 939 real submissions left 337 unaccepted; the five fixed pairs missed overflow, worst-shape TLE, format and language/size failures, and a green harness at 100% of the limit is not a safe judge margin.
- evidence: docs/Team/Research.md#7 (939 submissions: 150 TLE, 59 WA, 13 RE, 104 not submittable); bin/pre_submit.sh TEMPLATE -> gate PASS; BADWA/BADTLE/BADRE/BADMAN/BADBIG/BADCLS -> all exit 1
- falsified by: A new kit that ships the 12 classes and a green gate still gets a TLE/WA on the judge at the same rate as the old five-pair kits.
- consequences: gen.py imports bin/spoj_hardcases.py; test.sh gains the manifest audit and SAFETY=60; templates/spoj/USAGE.md and .spoj/AGENT_BRIEF.md updated; installed skill v17 in three host copies.
