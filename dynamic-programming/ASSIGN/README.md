# ASSIGN — Assignments (SPOJ)

<https://www.spoj.com/problems/ASSIGN/>

## Problem

Count the ways to give each of n students one distinct topic that student likes.
Each test case supplies an n by n grid of likes, and the answer fits in a signed 64-bit integer.

Input: first `caseCount`, then for each case `n` and `n` rows of `n` integers.
A 1 means the student likes that topic; a 0 means they refuse it.
Output: one line per case with that case's count.

| Item | Bound |
|---|---|
| Test cases `caseCount` | 1 to 80 |
| Students and topics `n` | 1 to 20 |
| Grid entries | 0 or 1 |
| Answer | fits signed 64-bit integer |
| Judge limit | 2997 ms |

The sample cases and their answers:

```
3
3
1 1 1
1 1 1
1 1 1
11
1 0 0 1 0 0 0 0 0 1 1
1 1 1 1 1 0 1 0 1 0 0
1 0 0 1 0 0 1 1 0 1 0
1 0 1 1 1 0 1 1 0 1 1
0 1 1 1 0 1 0 0 1 1 1
1 1 1 0 0 1 0 0 0 0 0
0 0 0 0 1 0 1 0 0 0 1
1 0 1 1 0 0 0 0 0 0 1
0 0 1 0 1 1 0 0 0 1 1
1 1 1 0 0 0 1 0 1 0 1
1 0 0 0 1 1 1 1 0 0 0
11
0 1 1 1 0 1 0 0 0 1 0
0 0 1 1 1 1 1 1 1 1 1
1 1 0 1 0 0 0 0 0 1 0
0 1 0 1 0 1 0 1 0 1 1
1 0 0 1 0 0 0 0 1 0 1
0 0 1 0 1 1 0 0 0 0 1
1 0 1 0 1 1 1 0 1 1 0
1 0 1 1 0 1 1 0 0 1 0
0 0 1 1 0 1 1 1 1 1 1
0 1 0 0 0 0 0 0 0 1 1
0 1 1 0 0 0 0 0 1 0 1
```

```
6
7588
7426
```

## Idea

Treat the set of assigned topics as an address, like filling seats in a row one by one.
The number of students already seated equals the number of topics in that set.
So one bitmask names both the current student and the used topics.

The algorithm is bitmask dynamic programming.
`dp[mask]` stores the ways to fill `mask` with the first `popcount(mask)` students.
Each state adds one liked, unused topic, so a state costs at most `n` updates.
Listing all `n!` assignments instead repeats the same prefixes many times.

One flat table of `2^20` counts is reused for every case.

## Why It Works

Four facts prove the count.

1. After `popcount(mask)` students are placed, the next student has a fixed index.
2. That student can only take topics with a 1 in `likedMasks[studentIndex]`.
3. Each unused topic leads to one new mask, and different topics give different masks.
4. Summing over the last choice counts each complete assignment exactly once.

The terms in the update:

| Term | Meaning |
|---|---|
| `waysByMask[mask]` | ways to assign the topics already in `mask` |
| `popCountOf[mask]` | index of the next student |
| `likedMasks[studentIndex]` | bits for the topics that student likes |
| `lowestTopic` | one set bit taken from the available topics |
| `fullMask` | all `n` topics assigned |

A generated trace for three students who like every topic:

```
mask 000 student 0 ways 1 topics [0, 1, 2]
mask 001 student 1 ways 1 topics [1, 2]
mask 010 student 1 ways 1 topics [0, 2]
mask 011 student 2 ways 2 topics [2]
mask 100 student 1 ways 1 topics [0, 1]
mask 101 student 2 ways 2 topics [1]
mask 110 student 2 ways 2 topics [0]
after mask 111 dp 6
```

The last line matches the first sample answer, six ways to give three topics to three students.

## Code

**Shared tables.** Built once and reused across cases.

```nim
const flushBlockBytes = 1 shl 18
const maxStudentCount = 20
const largestMask = 1 shl maxStudentCount
const firstDigitValue = 48
```

`largestMask` covers the largest legal `n`. `flushBlockBytes` is the 256 KiB output block.
These constants never change inside the case loop.

```nim
popCountOf.setLen(largestMask)
waysByMask.setLen(largestMask)
likedMasks.setLen(maxStudentCount)
popCountOf[0] = 0
for maskValue in 1 ..< largestMask:
  popCountOf[maskValue] = popCountOf[maskValue shr 1] + (maskValue and 1)
```

The recurrence fills `2^20` entries once. Later cases only read this table.
No per-case allocation happens here.

**Reader and writer.** Both walk one index and one buffer.

```nim
proc nextInt(inputData: string, scanPos: var int): int =
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    scanPos += 1
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + int(inputData[scanPos]) - firstDigitValue
    scanPos += 1
  return value
```

`scanPos` survives every call, so no token string is built.
The grid contains only nonnegative integers, so no sign branch is needed.

```nim
proc appendOutput(text: string, outputBuffer: var string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

One `stdout.write` flushes a full block. `setLen 0` reuses the allocation.

**Case loop.** Reads one grid, fills the flat table, emits one count.

```nim
  for maskValue in 0 .. fullMask:
    waysByMask[maskValue] = 0'i64
  waysByMask[0] = 1'i64
  for maskValue in 0 .. fullMask:
    let ways = waysByMask[maskValue]
    if ways == 0'i64:
      continue
    let studentIndex = popCountOf[maskValue]
    if studentIndex >= studentCount:
      continue
    var availableTopics = likedMasks[studentIndex] and (fullMask xor maskValue)
    while availableTopics != 0:
      let lowestTopic = availableTopics and -availableTopics
      availableTopics = availableTopics xor lowestTopic
      waysByMask[maskValue or lowestTopic] += ways
```

The `while` loop runs once per available topic. The bit trick isolates the lowest one.
Zero states are skipped, and the finished state adds no transitions.
`int64` holds every count, since the answer fits a signed 64-bit integer.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Input read | one pass over input bytes | input bytes |
| Popcount table | one pass over `2^20` masks | `2^20` integers |
| One case | `n * 2^n` updates | `2^n` counts |
| Output | one write per block | block buffer |

The table and counts are flat arrays shared by all cases.

| Measure | Big O |
|---|---|
| Time | O(c * n * 2^n) |
| Space | O(2^20) |

Listing assignments costs O(n!) per case, while the table costs O(n * 2^n).
