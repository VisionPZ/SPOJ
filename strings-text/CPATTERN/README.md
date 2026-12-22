# CPATTERN — Cow Patterns (SPOJ)

<https://www.spoj.com/problems/CPATTERN/>

## Problem

Farmer John remembers only the relative order of the spots on his K troublemaking cows: which ones tie and which of any pair has more spots. Given the spot counts of N cows in a line, find every length-K block whose relative order matches that remembered pattern.

The input starts with `N K S`, then N spot counts, then K pattern ranks. The output is the number B of matching starts, followed by the 1-based start position of each match, one per line.

| Item | Bound |
|---|---|
| Cows N | 1 to 100000 |
| Pattern length K | 1 to 25000 |
| Spot values and ranks | 1 to S, S at most 25 |
| Judge limit | 1 s, 1536 MB, 50000 B source |

The spot range S is tiny, and that bound drives the design.

The sample input:

```
9 6 10
5
6
2
10
10
7
3
2
9
1
4
4
3
2
1
```

The sample output:

```
1
3
```

## Idea

The trick is to compare order, not values: a block matches when each cow has the same number of shorter and tied cows around it as the pattern slot does. The pattern works like a stencil that records only ups and downs, the way a row of people sorted by height looks the same whatever the heights are.

The algorithm is order-preserving KMP (Knuth-Morris-Pratt) with a count array over the at most S spot values.

For each pattern slot q, two numbers are precomputed: `lessBefore`, how many earlier slots hold a smaller rank, and `equalBefore`, how many hold the same rank. A cow window of length q extends the match at slot q exactly when the window holds the same two counts for the new cow. On a mismatch, KMP falls back along the `failure` array and the window shrinks; on a full match, the start is recorded and the window falls back again. Every cow enters and leaves the window once, and one test reads at most S counters, so the scan costs O((N+K)·S).

The naive way compares all pairs inside every window, which costs O(N·K²) and dies on the large cases.

The takeaway: when the alphabet is tiny, a count array turns an order comparison into a constant-time prefix test.

## Why It Works

1. Two sequences of the same length are order-isomorphic exactly when each element has the same number of smaller elements and the same number of equal elements around it.
2. The `lessBefore` and `equalBefore` tables record those two numbers for every pattern prefix.
3. A window extends a matched prefix of length q exactly when its smaller-cow and equal-cow counts equal those two tables at q.
4. Order-isomorphism is an equivalence relation, so the usual KMP border argument holds and the `failure` array computed on the pattern is valid for the text.
5. `matched` stays between 0 and K-1 outside a recorded hit, so each cow enters and leaves the window once and the scan is amortized linear in N.
6. Each test sums at most S counters, which gives O((N+K)·S) total time.

The main terms:

| Term | Meaning |
|---|---|
| `lessBefore` | smaller pattern ranks before a slot |
| `equalBefore` | equal pattern ranks before a slot |
| `windowCount` | cows per spot value in the current window |
| `matched` | length of the pattern prefix matched so far |
| `failure` | KMP fallback length for each pattern prefix |

The table names the quantities that the scan maintains.

A script trace of the sample, showing the normalized rank of every window:

```
pattern ranks: 1 4 4 3 2 1
window at 1:      2 3 1 5 5 4   no
window at 2:      3 1 5 5 4 2   no
window at 3:      1 4 4 3 2 1   match
window at 4:      5 5 3 2 1 4   no
hits: 1 at position 3
```

Only the window at position 3 reproduces the pattern's rank sequence, which is the sample answer.

## Code

**Integer scanner.** One buffer holds the whole input and the scanner walks it by index.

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

The skip loop accepts any separator, so spaces, tabs, CRLF and blank lines all parse. Each call costs one pass over the token.

**Pattern tables.** For every slot, count the earlier ranks that are smaller and the earlier ranks that are equal.

```nim
for i in 0..<patternLength:
  var less = 0
  for rank in 1..<patternRanks[i]:
    less += patternCount[rank]
  lessBefore[i] = less
  equalBefore[i] = patternCount[patternRanks[i]]
  inc patternCount[patternRanks[i]]
```

The inner sum runs over at most S values, so the tables cost O(K·S).

**Failure array.** The same match test runs on the pattern against itself.

```nim
for i in 1..<patternLength:
  while matched > 0:
    var less = 0
    for rank in 1..<patternRanks[i]:
      less += windowCount[rank]
    if less == lessBefore[matched] and windowCount[patternRanks[i]] == equalBefore[matched]:
      break
    let fallback = failure[matched - 1]
    for j in (i - matched)..(i - fallback - 1):
      dec windowCount[patternRanks[j]]
    matched = fallback
  inc matched
  inc windowCount[patternRanks[i]]
  failure[i] = matched
```

Each fallback removes exactly the cows that leave the window, so the removals are amortized linear.

**Text scan.** The window slides over the cows and records every full match.

```nim
for i in 0..<cowCount:
  while matched > 0:
    var less = 0
    for rank in 1..<cowSpots[i]:
      less += windowCount[rank]
    if less == lessBefore[matched] and windowCount[cowSpots[i]] == equalBefore[matched]:
      break
    let fallback = failure[matched - 1]
    for j in (i - matched)..(i - fallback - 1):
      dec windowCount[cowSpots[j]]
    matched = fallback
  inc matched
  inc windowCount[cowSpots[i]]
  if matched == patternLength:
    answers.add(i - patternLength + 2)
    let fallback = failure[patternLength - 1]
    for j in (i + 1 - patternLength)..(i - fallback):
      dec windowCount[cowSpots[j]]
    matched = fallback
```

The offset `i - patternLength + 2` converts the 0-based end index into a 1-based start index.

## Complexity

Every phase is a pass over the input or the pattern.

| Phase | Time | Space |
|---|---|---|
| Read input | O(input bytes) | O(input bytes) |
| Pattern tables | O(K·S) | O(K + S) |
| Failure array | O(K·S) | O(K + S) |
| Text scan | O(N·S) | O(N + K + S) |
| Output | O(B) | O(B) |

The table shows the scan is linear in N when S is treated as the small constant it is.

| Measure | Big O |
|---|---|
| Time | O((N+K)·S) |
| Space | O(N + K + S + B) |

Checking every window by comparing all pairs inside it costs O(N·K²), which is why the count-array test matters.
