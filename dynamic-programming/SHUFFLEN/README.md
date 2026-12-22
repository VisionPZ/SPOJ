# SHUFFLEN — Shuffle Music (SPOJ)

<https://www.spoj.com/problems/SHUFFLEN/>

## Problem

A music player shuffles through N songs and never repeats one inside a session. A song heard in any earlier session is twice as likely to be picked as one never heard. Each session plays a uniformly random number of songs between its own low and high bound, and two sessions happen per day. Compute the expected number of days until every song has been heard, or IMPOSSIBLE when no song can ever play.

Input starts with T, then T lines of `N p1 q1 p2 q2`. Output is one line per case, `Case i: value` with seven decimals, or `Case i: IMPOSSIBLE`.

| Item | Bound |
|---|---|
| Test cases T | at most 10053 |
| Songs N | 1 to 75 |
| Morning songs | `0 <= p1 <= q1 <= 30` |
| Night songs | `0 <= p2 <= q2 <= 30` |
| Judge limit | 1 s, 1536 MB, 50000 B source |

The small N and q bounds are what let a two-dimensional table fit.

The sample input:

```
11
1 0 1 0 1
20 0 26 1 3
10 11 21 0 0
64 0 0 1 23
48 0 0 0 0
42 18 29 6 13
29 19 25 0 0
32 0 0 8 27
75 0 1 0 1
75 0 1 0 0
75 0 0 0 1
```

The sample output:

```
Case 1: 1.3333333
Case 2: 3.1143655
Case 3: 1.0000000
Case 4: 39.6303478
Case 5: IMPOSSIBLE
Case 6: 7.1950023
Case 7: 4.7682679
Case 8: 8.1514607
Case 9: 660.4533446
Case 10: 1320.4066892
Case 11: 1320.4066892
```

## Idea

The aha moment: only the number of unheard songs matters, never which songs they are. All unheard songs behave the same, and all heard songs behave the same.

It is like a bag with red and blue marbles where every blue marble counts double. Only how many of each color remain changes the odds of the next pull.

The program runs two small dynamic programs. The first one runs per song count N. For every rest count r and draw count k it computes the chance that a session hears j new songs. A state has `newRemain` unheard songs left and `oldRemain` heard ones left. The next pick is new with probability `newRemain / (newRemain + 2 * oldRemain)`. The second one walks rest counts from 1 to N. At each rest value the expected days depend only on smaller rest values and on itself. One division then closes the equation.

A session table costs `O(N^2 q)` once per distinct N, and each test case then costs `O(N^2)`. Tracking which songs were heard instead would need `2^N` states.

The takeaway: when every item of a kind is interchangeable, count the kinds and not the items.

## Why It Works

1. A session removes songs from the pool, so the next pick only sees how many new and old songs remain.
2. Heard songs carry weight 2 and unheard songs weight 1, so the total weight is `newRemain + 2 * oldRemain`.
3. The chance of hearing j new songs depends on N and r alone, never on the identities of the songs.
4. After a session the rest count can only drop, so the expectation equations form a triangular system ordered by rest.
5. The current rest value appears on both sides, and the coefficient is `morningSelf * nightSelf`, the chance that a whole day hears nothing new.
6. If both high bounds are zero, the day repeats forever with no progress, so the expected value is infinite and the answer is IMPOSSIBLE.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `rest` | songs never heard at the start of a session |
| `newRemain` | unheard songs left in the current session |
| `oldRemain` | already heard songs left in the current session |
| `totalWeight` | `newRemain + 2 * oldRemain` |
| `morningSelf` | chance the morning session hears nothing new |
| `nightSelf` | chance the night session hears nothing new |
| `expected[rest]` | expected days from a morning with rest unheard |
| `heardBefore[rest]` | expected days from a night with rest unheard |

The table names each quantity used by the recurrence.

A script trace for N = 2 with one song guaranteed per session:

```
rest=1  session distribution over new songs: j=0: 0.6667, j=1: 0.3333
  morningSelf=0.6667 nightSelf=0.6667 progress=0.0000 nightSum=0.0000
  stayFactor=0.5556 expected[1]=1.8000 heardBefore[1]=1.2000
rest=2  session distribution over new songs: j=0: 0.0000, j=1: 1.0000, j=2: 0.0000
  morningSelf=0.0000 nightSelf=0.0000 progress=1.2000 nightSum=1.8000
  stayFactor=1.0000 expected[2]=2.2000 heardBefore[2]=1.8000
answer for N=2: 2.2000
```

With two unheard songs the morning always hears one. The rest of the answer comes from the one-song state with its 2/3 chance of a repeat.

## Code

**Input scan.** One buffer holds all of stdin and a hand scanner reads each integer.

```nim
proc nextInt(): int =
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + int(inputData[scanPos]) - firstDigitValue
    inc scanPos
  value
```

The scanner skips any separator, so tabs, CRLF and blank lines all parse. It touches each byte once.

**Session distribution.** Weighted draws without replacement, one row per draw count.

```nim
      for drawnNew in 0..min(played, rest):
        let probability = drawProb[rowBase + drawnNew]
        if probability == 0.0:
          continue
        let newRemain = rest - drawnNew
        let oldRemain = oldBase + drawnNew
        let totalWeight = newRemain + 2 * oldRemain
        if totalWeight == 0:
          continue
        if newRemain > 0:
          drawProb[nextBase + drawnNew + 1] += probability * float(newRemain) / float(totalWeight)
        if oldRemain > 0:
          drawProb[nextBase + drawnNew] += probability * float(2 * oldRemain) / float(totalWeight)
```

A state with zero probability is skipped before the weight is used, which keeps unreachable states from producing a negative remainder. Each state is visited once per draw count.

**Expectation step.** The current rest value is solved out with one division.

```nim
      let stayFactor = 1.0 - morningSelf * nightSelf
      expected[rest] = (1.0 + progressSum + morningSelf * nightSum) / stayFactor
      heardBefore[rest] = nightSum + nightSelf * expected[rest]
```

`progressSum` collects the mornings that land on a smaller rest value, and `nightSum` collects the nights. `stayFactor` is the chance a full day hears nothing new.

**Output.** Fixed seven decimals by integer rounding, written through one block buffer.

```nim
    let scaled = answerValue[index] * float(decimalScale)
    let rounded = int64(scaled + 0.5)
    outputBuffer.add $(rounded div int64(decimalScale))
    outputBuffer.add '.'
    var fractionText = $(rounded mod int64(decimalScale))
    while fractionText.len < decimalDigits:
      fractionText = "0" & fractionText
    outputBuffer.add fractionText
```

Scaling by `10^7` turns rounding into an integer add of one half. The fraction is padded, so a half prints with seven digits.

## Complexity

The cost per phase:

| Phase | Time | Space |
|---|---|---|
| Input read | `O(input bytes)` | `O(input bytes)` |
| Session table | `O(N^2 q)` per distinct N | `O(N^2 q)` |
| Per test case | `O(N^2)` | `O(N)` |
| Output | `O(output bytes)` | block buffer |

The session table is the only term that grows faster than the input, and q is capped at 30.

The overall asymptotic bounds:

| Measure | Big O |
|---|---|
| Time | `O(input + distinctN * N^2 q + T * N^2)` |
| Space | `O(input + N^2 q)` |

Enumerating subsets of heard songs would cost `2^N` time and space per case, which is why the count-based state matters.
