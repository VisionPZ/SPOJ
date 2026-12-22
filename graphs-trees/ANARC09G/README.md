# ANARC09G — Stock Chase (SPOJ)

<https://www.spoj.com/problems/ANARC09G/>

## Problem

Companies own shares in other companies, so ownership forms a directed graph. A purchase `A -> B` is rejected when it would let a company control its own shares, directly or indirectly. The task is to count the rejected purchases.

Input holds one or more test cases. Each case starts with `N` companies and `T` transactions. Then `T` lines follow, each with a buyer `A` and a target `B`. The input ends with `0 0`. Output is one line per case: `k. R`, with the case number `k` and the rejected count `R`.

| Item | Bound |
|---|---|
| Companies N | 1 to 234 |
| Transactions T | 1 to 100000 |
| Buyer and target | 1 to N |
| Terminator | `0 0` |
| Judge limit | 2.113 s, 1536 MB, 50000 B source |

The sample input:

```
3 6
1 2
1 3
3 1
2 1
1 2
2 3
0 0
```

The sample output:

```
1. 2
```

## Idea

Think of a purchase as an arrow from buyer to target. A purchase is legal exactly when the arrow closes no loop. A table of who can reach whom answers that test with one bit lookup. This is online cycle detection in a directed graph, done with bitset transitive closure.

The reachability row of a company is a bitset over all companies, with its own bit set. For a purchase `A -> B`, read bit `A` of row `B`. If it is set, `B` already reaches `A` and the purchase is rejected, which also covers `A = B`. Otherwise accept it, and for every row that reaches `A`, OR in row `B`.

The check costs `O(N / 64)` and an accepted purchase costs `O(N * N / 64)`. The naive way runs a fresh graph search per purchase, `O(N + E)`, and pays it even when the answer is a single bit.

The takeaway: a small company count makes a full bitset reachability table cheaper than any clever search.

## Why It Works

1. Adding `A -> B` creates a cycle exactly when some path already runs from `B` back to `A`. A company reaches itself, so `A = B` is the same test.
2. `reachable[x]` always holds `x` plus every company reachable from `x`.
3. The rejection test reads bit `A` of `reachable[B]`, which is true exactly when `B` reaches `A`.
4. On acceptance, the new paths are exactly the pairs `(x, y)` where `x` reaches `A` and `B` reaches `y`. OR-ing `reachable[B]` into every row containing bit `A` adds exactly those pairs.
5. During the update `reachable[B]` cannot change, because `B` does not reach `A`. Row `B` is therefore not one of the rows being OR-ed, so the in-place update is safe.
6. Induction over the transactions keeps `reachable` exact after every step.

| Term | Meaning |
|---|---|
| `companyCount` | companies in the current test case |
| `wordCount` | 64-bit words per row, `ceil(companyCount / 64)` |
| `buyer` | company that buys shares, 0-based |
| `target` | company whose shares are bought, 0-based |
| `buyerMask` | one bit for `buyer` |
| `reachable` | flat `companyCount x wordCount` bitset table |
| `rejectedCount` | answer for the current test case |

The table names the quantities in the loop.

A script trace of the sample follows, showing the rows after each purchase:

```
t1: 1 -> 2  accepted (nothing reaches back); rows updated = [1]; rejects = 0
      reach = 1: {1,2}, 2: {2}, 3: {3}
t2: 1 -> 3  accepted (nothing reaches back); rows updated = [1]; rejects = 0
      reach = 1: {1,2,3}, 2: {2}, 3: {3}
t3: 3 -> 1  rejected (company 3 is already reachable from 1); rejects = 1
      reach = 1: {1,2,3}, 2: {2}, 3: {3}
t4: 2 -> 1  rejected (company 2 is already reachable from 1); rejects = 2
      reach = 1: {1,2,3}, 2: {2}, 3: {3}
t5: 1 -> 2  accepted (nothing reaches back); rows updated = []; rejects = 2
      reach = 1: {1,2,3}, 2: {2}, 3: {3}
t6: 2 -> 3  accepted (nothing reaches back); rows updated = [2]; rejects = 2
      reach = 1: {1,2,3}, 2: {2,3}, 3: {3}
```

The third purchase is rejected because row 1 already contains 3. The fifth is accepted again because row 2 never gained 1.

## Code

**Input scan.** Read all of stdin once, then walk it with a digit scanner.

```nim
var inputData = ""
var lineBuffer = ""
while readLine(stdin, lineBuffer):
  inputData.add lineBuffer
  inputData.add ' '
```

```nim
proc nextInt(): int =
  while scanPos < inputData.len and inputData[scanPos] notin {'0'..'9'}:
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    value = value * 10 + (int(inputData[scanPos]) - 48)
    inc scanPos
  value
```

The scanner skips any separator, so spaces, tabs, CRLF and blank lines all parse. It costs one pass over the input.

**Bitset table.** One row per company, `wordCount` words per row, reset per case.

```nim
  let wordCount = (companyCount + 63) div 64
  for index in 0..<companyCount * wordCount:
    reachable[index] = 0'u64
  for company in 0..<companyCount:
    reachable[company * wordCount + (company shr 6)] = 1'u64 shl (company and 63)
```

Each company starts with only its own bit, so a self purchase is rejected by the same check as a longer cycle.

**Transaction loop.** Check one bit, then propagate on acceptance.

```nim
    let targetRow = target * wordCount
    let buyerWord = buyer shr 6
    let buyerMask = 1'u64 shl (buyer and 63)
    if (reachable[targetRow + buyerWord] and buyerMask) != 0'u64:
      inc rejectedCount
    else:
      for company in 0..<companyCount:
        let row = company * wordCount
        if (reachable[row + buyerWord] and buyerMask) != 0'u64:
          for wordIndex in 0..<wordCount:
            reachable[row + wordIndex] = reachable[row + wordIndex] or reachable[targetRow + wordIndex]
```

A rejected purchase costs one test. An accepted one touches every row that reaches the buyer, at most `companyCount * wordCount` words.

**Output.** One buffered line per case, written once at the end.

```nim
  outputBuffer.add $caseNumber
  outputBuffer.add ". "
  outputBuffer.add $rejectedCount
  outputBuffer.add '\n'
  inc caseNumber
```

```nim
stdout.write outputBuffer
```

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read | `O(input bytes)` | `O(input bytes)` |
| Reset per case | `O(N * ceil(N / 64))` | `O(N * ceil(N / 64))` |
| Rejected purchase | `O(1)` | `O(1)` |
| Accepted purchase | `O(N * ceil(N / 64))` | `O(1)` |
| Output | `O(cases)` | `O(cases)` |

| Measure | Big O |
|---|---|
| Time | `O(input bytes + T * N * ceil(N / 64))` |
| Space | `O(input bytes + N * ceil(N / 64))` |

A fresh search per purchase is `O(T * (N + E))` and repeats work the closure table already did.
