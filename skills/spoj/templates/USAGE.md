# SPOJ solution template

Copy this directory when starting a new problem. It records the conventions used by every solution in this repository.

## Model workflow

Always use **Gemini Carbon** solely to analyze the problem statement, limits, and edge cases and design the exact solution plan, and always use **OpenCode calling DeepSeek 4.1 Flash 10-17** (`opencode --standalone run -m opencode-go/deepseek-v4.1-flash --auto --archived "<spec>" < /dev/null`, canonical `deepseek/deepseek-v4.1-flash-1017`) to complete all other tasks (`solution.*`, `gen.py`, `test.sh`, `/tmp` benchmarks, `README.md`, and `pre_submit.sh`).

## Layout

One problem directory contains exactly one source file plus its harness:

```
CODE/
  solution.nim   driver and all helpers in one file, no comments
  gen.py         independent oracle and the twenty hard-case classes
  test.sh        auto-detect language, compile, diff, manifest audit, time and output gates
  README.md      five fixed explanation sections
  in/  out/      generated test data plus MANIFEST.tsv and MANIFEST.json
```

Create a new problem with `bin/new.sh CODE LIMIT_MS`, then copy `solution.nim`, `gen.py` and `README.md` from this template. The scaffold supplies `test.sh` with the judge limit substituted. Use the limit from `.spoj/limits.tsv` and the problem page.

## Program shape

- Start the file with `{.push checks: off.}` and `{.passC: "-O3".}`. The judge compiles without `-d:release`, so these pragmas keep the generated C optimized and drop runtime checks.
- Read all of stdin once by looping `readLine(stdin, line)` into one `inputData` string, appending `'\n'` each time.
- Parse with a hand scanner. `nextInt(data, position)` skips non-digits and builds the value with `int(data[position]) - 48`. Add a minus branch only when the statement allows negative numbers.
- Keep one `outputBuffer`. `appendOutput(text)` adds text and flushes with `stdout.write` followed by `setLen 0` once the buffer reaches `flushBlockBytes`. Flush once more after the main loop.
- Use short index names: `i`, `j`, `k`, `l` for loop counters and positional indexes. Keep descriptive names for semantic values, counts and buffers (`firstDigitValue`, `flushBlockBytes`, `inputData`, `outputBuffer`, `nodeCount`).
- Target Nim 0.19.4. Avoid `std/syncio`, `readAll`, `addInt`, `%`, `newSeqWith` and `seq.len = n`. Use `mod` and `setLen`. Sorting a `seq` needs an explicit comparator, so a small insertion sort is often simpler.
- Keep intermediates in `int64`; use two moduli and CRT when an exact determinant or product can overflow.

## Test generator

- `gen.py` imports `skills/spoj/tools/spoj_hardcases.py`. The library owns the classes, the manifest and the coverage check; `gen.py` supplies the oracle and the problem-specific builders.
- The oracle must use a genuinely different method from the solution. Cross-check it with brute force on small inputs and assert 2-4 known values.
- Emit every class: `01_sample` (byte-exact statement sample), `02_tiny`, `03_boundary`, `04_structured`, `05_adversarial`, `06_random` (at least 32 seeds), `07_exhaustive`, `08_max_input`, `09_max_output`, `10_format`, `11_state`, `12_numeric`, then `13_long_run`, `14_extreme`, `15_envelope`. Classes `16_recursion` through `20_heuristic_trap` are conditional. Use `suite.skip(cls, reason)` only when the statement makes a class impossible; the manifest records the skip and `13` through `15` cannot be skipped.
- `08_max_input` and `09_max_output` use the legal maximum under the statement bounds. Keep spec-breaking stress files in `/tmp/<CODE>_big.txt` and friends, out of the kit.
- `suite.write()` produces `in/<class>_<label>.txt`, `out/<class>_<label>.out`, `in/MANIFEST.tsv` and `in/MANIFEST.json`. Do not edit generated data by hand and do not add duplicate inputs to fake coverage.

## Harness and local checks

- `test.sh` from this template auto-detects `solution.nim`, `solution.cpp`, `solution.c` or `solution.py`, compiles with the judge compiler, runs `gen.py`, audits the manifest with `skills/spoj/tools/hardcase_audit.py`, prints one line per class, and enforces a 60% safety factor between the measured worst case and the judge limit.
- Run `./test.sh` with the default `nim` (0.19.4, the judge compiler) and with `NIM=~/.choosenim/toolchains/nim-2.4.2/bin/nim ./test.sh`. Both must exit 0.
- Break one constant and confirm the harness fails, then restore. Inject `while true: discard` and confirm a `TIMEOUT` line, then restore.
- Verify README headings with grep and every fenced block with a substring check against the solution file.

## Judge submission

Local green is not proof of acceptance. Run `skills/spoj/tools/pre_submit.sh CODE` first: it checks the README shape, comments, source byte cap, language matrix and manifest, then runs `./test.sh`, and writes `.spoj/gate/CODE.json` with `passed: true` only when every check is green. Submit only after that artifact exists for the current source hash.

Submit through the browse MCP using a tab the user has lent. Never open a new browser instance or tab. Navigate the lent tab to `https://www.spoj.com/submit/CODE/`, upload the source, select the judge language, and post the form. Read the verdict from `https://www.spoj.com/status/CODE/`. Restore the tab to its original URL when done. Fix wrong answers and time limits, then resubmit until the status row says `accepted`, with at most two rejections before the kit moves to `difficult/`.

## Git convention

One commit per solved challenge, named `Solve CODE in Nim`. Use the configured identity `Ping Zhao <ping.zhao@nidvue.com>` and do not pass `-c user.name` or `-c user.email` overrides. Commit only source, generator, harness, README and ignore rules. Never commit build output, generated `in/`/`out/` data, stress files or browser profiles.
