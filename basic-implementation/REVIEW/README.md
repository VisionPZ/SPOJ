# REVIEW — Peer Review (SPOJ)

<https://www.spoj.com/problems/REVIEW/>

## Problem

Each conference test case lists `N` authors (one paper each) with an institution label and the `K` papers each author must review. Count how many papers violate at least one review rule.

Every paper must satisfy three rules:

- It receives exactly `K` reviews.
- No reviewer comes from the same institution as its author (including the author).
- No reviewer checks the same paper more than once.

Input repeats test cases until a line contains `0 0`. Print `NO PROBLEMS FOUND` for zero violations, `1 PROBLEM FOUND` for one, and `P PROBLEMS FOUND` for `P` violations.

The constraints and limits from the statement:

| Item | Bound |
|---|---|
| Reviews per paper (`K`) | `1` to `5` |
| Papers and authors (`N`) | `1` to `1000` |
| Institution name | `1` to `9` ASCII letters (`A-Z`, `a-z`) |
| Judge limits | `1 s`, `1536 MB`, `50000 B` source |

The small limits on `K` and name length let the program store every state in fixed arrays.

The sample input:

```
2 3
UCM 2 3
UAM 1 3
UPM 1 2
2 3
UCM 2 3
UAM 1 2
UPM 2 2
0 0
```

The sample output:

```
NO PROBLEMS FOUND
3 PROBLEMS FOUND
```

## Idea

Pack each institution name into one 64-bit integer and check every rule with flat arrays, like stamping a paper's checklist card as assignments arrive. Read the whole input once into memory and store each author's code and `K` assigned paper IDs. Count reviews and spot duplicates during parsing, check institutions in a second pass, and count flagged papers once.

Scanning `K` items per author avoids hash maps, string copies, and dynamic allocations. The naive approach compares raw strings or builds sets per paper inside every case. A flat array pass does `O(K * N)` work per test case.

## Why It Works

Four facts guarantee exact results without string tables or hash collisions.

1. Each letter maps to a nonzero 6-bit value (`1` to `52`), so shifting by `6` bits per letter produces a unique integer for every name.
2. Nine letters need at most `54` bits, which fits inside a signed 64-bit integer with zero collisions and case sensitivity preserved.
3. Checking `institutionCodes[paperId] == reviewerInstitution` catches both same-institution reviews and self-reviews in one comparison.
4. Counting every entry in `reviewCounts[paperId]` works because duplicate reviews already set `paperHasProblem[paperId] = true` regardless of the count.

The key terms and formulas:

| Term | Meaning |
|---|---|
| `letterValue` | `1..26` for `A..Z`, `27..52` for `a..z` |
| `code` | `(code shl 6) or letterValue`, unique per name |
| `rowStart` | `(authorIdx - 1) * reviewsPerPaper` in `assignedPapers` |
| `problemCount` | papers with `paperHasProblem` or `reviewCounts != reviewsPerPaper` |

Each paper counts at most once, even when it breaks all three rules.

The trace of the second sample case:

```
Case: K=2, N=3
Author 1 (UCM, code=86221) reviews [2, 3]
Author 2 (UAM, code=86093) reviews [1, 2]
Author 3 (UPM, code=87053) reviews [2, 2]
Paper 1: reviews=1, status=PROBLEM (count 1 != 2)
Paper 2: reviews=4, status=PROBLEM (duplicate by author 3, same institution (UAM) by author 2, count 4 != 2)
Paper 3: reviews=1, status=PROBLEM (count 1 != 2)
Answer: 3 PROBLEMS FOUND
```

Paper `2` breaks all three rules, yet the total stays `3 PROBLEMS FOUND`.

## Code

**Limits and input buffer.** Define fixed bounds and read all input once into one string.

```nim
const firstDigitValue = 48
const firstUpperValue = 65
const firstLowerValue = 97
const upperLetterCount = 26
const bitsPerLetter = 6
const flushBlockBytes = 1 shl 18
const maxPaperCount = 1000
const maxReviewsPerPaper = 5
const maxTotalReviews = maxPaperCount * maxReviewsPerPaper

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0
```

Reading line by line into `inputData` strips `CRLF` endings and handles a missing final newline. No later code touches standard input. Cost is one linear pass over input bytes.

**Hand integer scanner.** Parse non-negative integers directly from `inputData`.

```nim
proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  return value
```

Skipping non-digits handles spaces, tabs, blank lines, and leading zeros without allocating tokens. Stopping at `data.len` avoids reading past EOF. Cost is linear in the digits read.

**Institution packer.** Encode one ASCII institution label into a unique 64-bit integer.

```nim
proc nextInstitutionCode(data: string, pos: var int): int64 =
  while pos < data.len and data[pos] <= ' ':
    pos += 1
  var code = 0'i64
  while pos < data.len and data[pos] > ' ':
    let letterByte = int64(data[pos])
    let letterValue =
      if letterByte <= 90'i64:
        letterByte - firstUpperValue + 1'i64
      else:
        letterByte - firstLowerValue + upperLetterCount + 1'i64
    code = (code shl bitsPerLetter) or letterValue
    pos += 1
  return code
```

Nonzero codes make names of different lengths distinct, so `A` (`1`) never equals `AA` (`65`). Uppercase and lowercase letters occupy separate ranges (`1..26` and `27..52`). Cost is one pass over the name's characters.

**Buffered output.** Batch output lines and flush in 256 KiB blocks.

```nim
var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

Calling `setLen 0` reuses the buffer without extra heap allocations. Writing in large blocks avoids per-line stream overhead.

**Global state arrays.** Allocate all per-case storage once outside the test loop.

```nim
var institutionCodes: array[maxPaperCount + 1, int64]
var reviewCounts: array[maxPaperCount + 1, int]
var paperHasProblem: array[maxPaperCount + 1, bool]
var assignedPapers: array[maxTotalReviews, int]
```

These fixed arrays hold `N <= 1000` papers and `K * N <= 5000` review entries with no per-case allocation. Total size is under 40 KiB.

**Main check loop.** Reset active entries, read reviews, flag violations, and append the answer.

```nim
while true:
  let reviewsPerPaper = nextInt(inputData, scanPos)
  let paperCount = nextInt(inputData, scanPos)
  if reviewsPerPaper == 0 and paperCount == 0:
    break

  for paperIdx in 1..paperCount:
    reviewCounts[paperIdx] = 0
    paperHasProblem[paperIdx] = false

  for authorIdx in 1..paperCount:
    institutionCodes[authorIdx] = nextInstitutionCode(inputData, scanPos)
    let rowStart = (authorIdx - 1) * reviewsPerPaper
    for slotIdx in 0..<reviewsPerPaper:
      let paperId = nextInt(inputData, scanPos)
      assignedPapers[rowStart + slotIdx] = paperId
      reviewCounts[paperId] += 1
      for earlierIdx in 0..<slotIdx:
        if assignedPapers[rowStart + earlierIdx] == paperId:
          paperHasProblem[paperId] = true

  for authorIdx in 1..paperCount:
    let reviewerInstitution = institutionCodes[authorIdx]
    let rowStart = (authorIdx - 1) * reviewsPerPaper
    for slotIdx in 0..<reviewsPerPaper:
      let paperId = assignedPapers[rowStart + slotIdx]
      if institutionCodes[paperId] == reviewerInstitution:
        paperHasProblem[paperId] = true

  var problemCount = 0
  for paperIdx in 1..paperCount:
    if paperHasProblem[paperIdx] or reviewCounts[paperIdx] != reviewsPerPaper:
      problemCount += 1

  if problemCount == 0:
    appendOutput("NO PROBLEMS FOUND\n")
  elif problemCount == 1:
    appendOutput("1 PROBLEM FOUND\n")
  else:
    appendOutput($problemCount)
    appendOutput(" PROBLEMS FOUND\n")

if outputBuffer.len > 0:
  stdout.write outputBuffer
  outputBuffer.setLen 0
```

Resetting `1..paperCount` prevents state from leaking across cases. Deferring the institution check until all `paperCount` codes load prevents reading uninitialized targets when `paperId > authorIdx`. Checking `earlierIdx` catches duplicates in at most `K * (K - 1) / 2` steps per author.

## Complexity

The cost breaks down across three linear phases.

| Phase | Time | Space |
|---|---|---|
| Input read and scan | `O(input bytes)` | `O(input bytes)` |
| Duplicate and count pass | `O(K^2 * N)` per case | `O(K * N)` fixed arrays |
| Institution and final pass | `O(K * N)` per case | `O(N)` fixed arrays |
| Output | `O(output bytes)` | `O(1)` block buffer |

Because `K <= 5`, the duplicate loop runs at most `10` checks per author.

The overall asymptotic bounds:

| Measure | Big O |
|---|---|
| Time | `O(input bytes + sum(K^2 * N))` |
| Space | `O(input bytes + K * N)` |

Hash-based string checks allocate memory and risk collisions, while integer packing and flat arrays stay exact and linear.
