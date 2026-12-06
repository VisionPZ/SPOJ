# RESEARCH - market, competitors, state of the art

Owner: Product Manager. Every claim carries a source and an access date; anything
unverified is marked UNVERIFIED.

Related: [Project](Project.md) · [Plan](Plan.md) · [Board](Board.md) · [Architecture](Architecture.md) · [Decisions](Decisions.md) · [Design](Design.md) · [Risks](Risks.md) · [Costs](Costs.md) · [Archive](Archive.md)

## 1. Problem and users

## 2. Alternatives compared

| solution | approach | strengths | weaknesses | licence / price | relevance |
|---|---|---|---|---|---|
| | | | | | |

## 3. State of the art

- Dominant techniques and why: ...
- Changes in the last 12-18 months: ...
- Benchmarks (numbers, not adjectives): ...

## 4. What practitioners ship

## 5. Gap analysis

| gap | evidence | opportunity | risk | recommendation |
|---|---|---|---|---|
| | | | | |

## 6. Recommendation

<build this, not that, because ...>

## Sources

- [title](https://full-url) - accessed YYYY-MM-DD

## 7. Failure-driven hard-case evidence (2026-12-03)

The hard-case upgrade is grounded in the 939 submissions attempted on 2026-12-02: 602 accepted, 337 unaccepted. The unaccepted set splits into 150 TLE, 59 WA, 13 RE, 7 partial, 104 not submittable (87 language matrix, 12 source byte cap, 2 disabled, 3 wrong code) and 4 pending or missing testcases.

| Mandatory class | Observed failure it targets | Evidence |
|---|---|---|
| `01_sample` | byte-shape drift | rejected kits with a correct algorithm but wrong trailing newline |
| `02_tiny` | empty/degenerate logic | WA on n=1 and zero-second operands |
| `03_boundary` | min/max and off-by-one | boundary-index WA |
| `04_structured` | shape assumptions | sorted/duplicate cases missed by random-only tests |
| `05_adversarial` | worst shape, anti-greedy | 150 TLE, mostly `greedy-search-enumeration` |
| `06_random` | rare WA | single-seed kits passed the sample and failed the judge |
| `07_exhaustive` | logic gaps | small-space cases expose rules random tests miss |
| `08_max_input` | IO/memory/time | TLE from per-case rebuild and slow scanners |
| `09_max_output` | output path | TLE from per-line writes at max output |
| `10_format` | blank lines, CRLF, spare spaces | parser WA on legal whitespace |
| `11_state` | leaked state between cases | WA only on multi-case files |
| `12_numeric` | 64-bit overflow, precision | 13 RE and several WA from int64 products and sums |

The gate that enforces the mapping is `bin/pre_submit.sh`, which refuses any kit without a complete `in/MANIFEST.json`, a 60% time margin and a green harness, and records `.spoj/gate/CODE.json` bound to the source SHA-256.
