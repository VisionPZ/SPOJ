# STRANG — English (SPOJ)

Problem URL: https://www.spoj.com/problems/STRANG/

## Problem

You receive one lowercase string `S`.
Every contiguous substring (word) has an importance score equal to its length times its number of occurrences in `S`.
Find the largest importance score among all substrings of `S`.

Input contains one line holding the string `S` of lowercase letters `'a'` through `'z'`.
Output prints one integer: the maximum value of `length * count`.

These bounds define every valid input and judge run.

| Item | Value |
| --- | --- |
| String length `n` | `1 <= n <= 100000` |
| Alphabet | `'a'..'z'` (`26` letters) |
| Maximum answer | `2500050000` (`50000 * 50001`) |
| Time limit | `1 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

This table shows both statement samples.

| Input | Output |
| --- | --- |
| `abcabcdddlo` | `11` |
| `aaaaaa` | `12` |

In the first sample, the full string gives `11 * 1 = 11`.
In the second sample, `"aaa"` gives `3 * 4 = 12` and `"aaaa"` gives `4 * 3 = 12`.

## Idea

Think of sorting words into folders where every word in a folder always finishes at the exact same positions in the text.
A suffix automaton (a compact state machine that recognizes all substrings) builds those folders in one left-to-right pass over `S`.
Within each folder, every word occurs the same number of times, so only the longest word can maximize `length * count`.

Building the machine and summing folder counts takes `O(n)` time and `O(n)` space for a fixed 26-letter alphabet.
Checking every substring directly takes `O(n^2)` time, which fails once `n` reaches `100000`.

One linear pass groups all substrings, counts their occurrences, and returns the top score.

## Why It Works

1. Define the end-position set of a substring as the list of ending indices where it appears in `S`.
   Two substrings belong to the same suffix-automaton state if and only if they share the exact same end-position set.
2. Every substring inside one state has the same occurrence count.
   Multiplying that count by `maxLength[state]` beats every shorter word in the same state.
3. Each state links to the longest suffix belonging to a different, larger end-position set through `suffixLink`.
   Those links form a tree rooted at state `0`.
4. Adding character `pos` creates one new state with `occurrenceCount = 1` for the prefix ending at `pos`.
   Cloned states start with `occurrenceCount = 0` so no prefix gets counted twice.
5. Walking states from largest `maxLength` down to `1` visits every child before its parent.
   Adding `occurrenceCount[state]` into `occurrenceCount[suffixLink[state]]` produces the exact count for every state.
6. The maximum score for `n = 100000` is `50000 * 50001 = 2500050000`.
   That exceeds signed 32-bit integers, so the score uses 64-bit arithmetic (`int64`).

This table maps each formula term to its role.

| Term | Meaning |
| --- | --- |
| `maxLength[state]` | Length of the longest substring in `state` |
| `occurrenceCount[state]` | Number of times every substring in `state` appears in `S` |
| `suffixLink[state]` | Parent state whose end-position set strictly contains `state` |
| `stateCap` | Upper bound `2 * n + 2` on total states |

This worked example traces every non-root state for the string `"ababa"`.

| State | `suffixLink` | `maxLength` | `occurrenceCount` | Score | Longest word | Substrings in state |
| --- | --- | --- | --- | --- | --- | --- |
| `1` | `0` | `1` | `3` | `3` | `a` | `a` |
| `2` | `0` | `2` | `2` | `4` | `ab` | `b`, `ab` |
| `3` | `1` | `3` | `2` | `6` | `aba` | `ba`, `aba` |
| `4` | `2` | `4` | `1` | `4` | `abab` | `bab`, `abab` |
| `5` | `3` | `5` | `1` | `5` | `ababa` | `baba`, `ababa` |

State `3` holds `"ba"` and `"aba"`, both appearing twice, so the longest word `"aba"` yields the winning score `3 * 2 = 6`.

## Code

Bulk input reads stdin once into a single buffer before scanning.

```nim
proc readAllInput(): string =
  result = newStringOfCap(readChunkBytes)
  var chunk = newString(readChunkBytes)
  while true:
    let bytesRead = readBuffer(stdin, addr chunk[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let prevLen = result.len
    result.setLen(prevLen + bytesRead)
    copyMem(addr result[prevLen], addr chunk[0], bytesRead)
```

Each call fills up to `65536` bytes without per-line syscalls.
The loop stops at EOF and copies only the bytes read into `result`.
Total cost is linear in the input byte count.

The hand scanner isolates the lowercase word while skipping surrounding whitespace.

```nim
proc nextLowerWord(inputData: string, scanPos: var int, wordStart: var int, wordEnd: var int): bool =
  let totalLen = inputData.len
  while scanPos < totalLen and (inputData[scanPos] < 'a' or inputData[scanPos] > 'z'):
    inc(scanPos)
  if scanPos >= totalLen:
    return false
  wordStart = scanPos
  while scanPos < totalLen and inputData[scanPos] >= 'a' and inputData[scanPos] <= 'z':
    inc(scanPos)
  wordEnd = scanPos
  return true
```

It ignores spaces, tabs, blank lines, and carriage returns around the string.
Returning indices `wordStart` and `wordEnd` avoids allocating a copy of the word.
If no lowercase letter appears, `main` keeps the score at `0`.

The suffix automaton builds all equivalence states in one pass over the word.

```nim
    var parentState = lastState
    while parentState != -1 and transitions[parentState * alphabetSize + letterIdx] == 0'i32:
      transitions[parentState * alphabetSize + letterIdx] = int32(currentState)
      parentState = int(suffixLink[parentState])
    if parentState == -1:
      suffixLink[currentState] = 0'i32
    else:
      let targetState = int(transitions[parentState * alphabetSize + letterIdx])
      if maxLength[parentState] + 1'i32 == maxLength[targetState]:
        suffixLink[currentState] = int32(targetState)
      else:
        let cloneState = stateCount
        inc(stateCount)
        maxLength[cloneState] = maxLength[parentState] + 1'i32
        let cloneOffset = cloneState * alphabetSize
        let targetOffset = targetState * alphabetSize
        copyMem(addr transitions[cloneOffset], addr transitions[targetOffset], alphabetSize * sizeof(int32))
        suffixLink[cloneState] = suffixLink[targetState]
        while parentState != -1 and transitions[parentState * alphabetSize + letterIdx] == int32(targetState):
          transitions[parentState * alphabetSize + letterIdx] = int32(cloneState)
          parentState = int(suffixLink[parentState])
        suffixLink[targetState] = int32(cloneState)
        suffixLink[currentState] = int32(cloneState)
```

No transition ever targets root `0`, so zero marks a missing edge without pre-filling `-1`.
Cloning copies `26` integers with `copyMem` and keeps `occurrenceCount[cloneState]` at `0`.
Amortized work stays linear because `stateCount` never exceeds `2 * n - 1` for `n >= 2`.

Counting sort orders states by length without recursion, then propagates occurrence counts upward.

```nim
  var bestScore = 0'i64
  for orderIdx in countdown(stateCount - 1, 1):
    let stateIdx = int(orderStates[orderIdx])
    let score = int64(maxLength[stateIdx]) * int64(occurrenceCount[stateIdx])
    if score > bestScore:
      bestScore = score
    let linkState = int(suffixLink[stateIdx])
    occurrenceCount[linkState] = occurrenceCount[linkState] + occurrenceCount[stateIdx]
  return bestScore
```

Walking `orderIdx` downward guarantees every child updates its parent before that parent is scored.
Casting both factors to `int64` prevents overflow on `2500050000` at `n = 100000`.
Stopping at `1` skips root state `0`, whose `maxLength` is `0`.

Output appends into a fixed `262144`-byte buffer and flushes before exit.

```nim
  var outputBuffer = newStringOfCap(flushBlockBytes)
  outputBuffer.add($bestScore)
  outputBuffer.add('\n')
  if outputBuffer.len >= flushBlockBytes:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
```

The block check resets the buffer with `setLen(0)` whenever it reaches `flushBlockBytes`.
The final check writes the remaining answer bytes in one call.

## Complexity

This table lists time and space cost for each phase and the full program.

| Phase | Time | Space |
| --- | --- | --- |
| Bulk read and word scan | `O(L)` for `L` input bytes | `O(L)` |
| Suffix automaton build | `O(n * A)` for alphabet `A = 26` | `O(n * A)` |
| Counting sort and count pass | `O(n)` | `O(n)` |
| Buffered output write | `O(1)` | `O(1)` fixed block |
| Total | `O(L + n * A)` | `O(L + n * A)` |

With `A = 26` fixed, runtime simplifies to `O(n)` and memory stays near `25 MB` at `n = 100000`.
A direct check over all substrings takes `O(n^2)` time, which requires billions of steps at maximum length.

The suffix automaton solves the largest legal string in one linear pass with no recursion and no overflow.
