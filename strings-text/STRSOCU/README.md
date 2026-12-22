# STRSOCU — Strings (SPOJ)

https://www.spoj.com/problems/STRSOCU/

## Problem

Each test case gives two lowercase strings and a positive integer `K`. Count how many distinct non-empty substrings of the first string appear in the second string exactly `K` times, allowing overlaps.

Input starts with the test case count `T`. Each test case contains three lines: the first string, the second string, and the integer `K`.

For each test case numbered from `1`, print `Case #i:` on one line and the integer count on the next line.

The table below lists the problem constraints and judge limits.

| Item | Bound |
|---|---|
| Test cases `T` | Positive integer (not bounded in statement) |
| First string length | `1` to `8,000` lowercase letters |
| Second string length | `1` to `8,000` lowercase letters |
| Target count `K` | `1` to `min(len(first), len(second))` |
| Time limit | `2 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The sample below shows the exact input and output layout.

Input:

```text
3
egyptnational
ecpc
1
egyptnational
ecpc
2
fastlast
bestmost
2
```

Output:

```text
Case #1:
2
Case #2:
0
Case #3:
3
```

## Idea

Think of a suffix automaton (a compressed map of all substrings) as a filing cabinet that groups substrings with the exact same ending positions into one drawer. Build that cabinet from the second string so every drawer already knows how often its substrings appear. Walk the first string through the cabinet once, record the deepest match inside each drawer, and sum the valid lengths.

Scanning every distinct substring of the first string and searching the second string costs cubic time, which is far too slow at length `8,000`. The automaton visits each character of both strings in linear time.

## Why It Works

1. Every non-empty substring of the second string belongs to exactly one automaton state `s` (`s >= 1`).
2. State `s` holds all substrings of its equivalence class with lengths in `(maxLen[link[s]], maxLen[s]]`, where `link[s]` points to the longest proper suffix in a different class.
3. All substrings inside the same state `s` share the same set of ending positions in the second string, so they share the exact same occurrence count `occCount[s]`.
4. Only newly added non-clone states receive an initial count of `1`, and summing counts from children to parents along `link` computes every `occCount[s]`.
5. When scanning the first string, keeping the longest matching suffix `(scanState, matchLen)` guarantees `maxLen[link[scanState]] < matchLen <= maxLen[scanState]` whenever `scanState > 0`.
6. Recording `bestMatch[scanState] = max(bestMatch[scanState], matchLen)` captures the longest substring of the first string seen in that state.
7. Because every shorter string in a state is a suffix of a longer one, propagating any matched state to its `link` parent sets `bestMatch[parent]` to `maxLen[parent]`.
8. Each state with `bestMatch[s] > 0` and `occCount[s] == K` contributes `bestMatch[s] - maxLen[link[s]]` distinct matching substrings.

The table below lists each array role in the automaton.

| Array | Meaning |
|---|---|
| `transitions` | Flat `state * 26 + letter` table (`0` means no edge) |
| `link` | Suffix-link parent state (`-1` for root state `0`) |
| `maxLen` | Longest substring length represented by the state |
| `occCount` | Number of ending positions in the second string |
| `bestMatch` | Longest substring length matched from the first string |
| `lenCounts` | Prefix buckets for counting-sorting states by `maxLen` |
| `sortedOrder` | State indices ordered from shortest to longest `maxLen` |

Zero is a safe missing-edge sentinel because no transition ever enters the empty-string root state `0`.

The script-generated trace below runs `first = "ababa"`, `second = "ababa"`, and `K = 2`.

| State | `maxLen` | `link` | `maxLen[link]` | `occCount` | `bestMatch` | Added |
|---|---|---|---|---|---|---|
| `1` | `1` | `0` | `0` | `3` | `1` | `0` |
| `2` | `2` | `0` | `0` | `2` | `2` | `2` |
| `3` | `3` | `1` | `1` | `2` | `3` | `2` |
| `4` | `4` | `2` | `2` | `1` | `4` | `0` |
| `5` | `5` | `3` | `3` | `1` | `5` | `0` |

States `2` (`"ab"`, `"b"`) and `3` (`"aba"`, `"ba"`) each occur `2` times, giving a total answer of `4`.

## Code

Bulk input and hand scanner read all bytes once without allocating per token.

```nim
proc readAllInput(): string =
  result = newString(0)
  var chunkBuffer = newString(readChunkBytes)
  while true:
    let bytesRead = stdin.readBuffer(addr chunkBuffer[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let previousLen = result.len
    result.setLen(previousLen + bytesRead)
    copyMem(addr result[previousLen], addr chunkBuffer[0], bytesRead)

proc nextInt(inputData: string, inputLen: int, scanPos: var int): int =
  while scanPos < inputLen and inputData[scanPos] <= ' ':
    scanPos += 1
  var value = 0
  while scanPos < inputLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + (int(inputData[scanPos]) - digitZeroValue)
    scanPos += 1
  return value

proc nextWordRange(
  inputData: string,
  inputLen: int,
  scanPos: var int,
  wordStart: var int,
  wordEnd: var int
): bool =
  while scanPos < inputLen and inputData[scanPos] <= ' ':
    scanPos += 1
  if scanPos >= inputLen:
    return false
  wordStart = scanPos
  while scanPos < inputLen and inputData[scanPos] > ' ':
    scanPos += 1
  wordEnd = scanPos
  return true
```

`nextWordRange` returns slice bounds into `inputData` so string scanning allocates zero memory. Skipping bytes `<= ' '` handles blank lines, tabs, and `CRLF` endings. This pass costs linear time in input size.

State initialization zeroes only the `26` transition slots of each allocated state.

```nim
proc initState(
  transitions: var seq[int32],
  link: var seq[int32],
  maxLen: var seq[int32],
  occCount: var seq[int32],
  bestMatch: var seq[int32],
  stateIndex: int,
  lengthValue: int32,
  linkValue: int32,
  initialOcc: int32
) =
  zeroMem(addr transitions[stateIndex * alphabetSize], alphabetSize * sizeof(int32))
  link[stateIndex] = linkValue
  maxLen[stateIndex] = lengthValue
  occCount[stateIndex] = initialOcc
  bestMatch[stateIndex] = 0
```

Resetting per allocated row avoids wiping unused capacity between short test cases. Cloned states copy their row with `copyMem` and start with `initialOcc = 0`. Cost per state is `26` integer slots.

The build loop inserts each letter of the second string into the automaton.

```nim
  for pos in secondStart ..< secondEnd:
    let charCode = int(inputData[pos]) - lowerCaseBase
    let curState = stateCount
    stateCount += 1
    initState(
      transitions,
      link,
      maxLen,
      occCount,
      bestMatch,
      curState,
      maxLen[lastState] + 1,
      0,
      1
    )

    var walkState = lastState
    while walkState != -1 and transitions[walkState * alphabetSize + charCode] == 0:
      transitions[walkState * alphabetSize + charCode] = int32(curState)
      walkState = int(link[walkState])

    if walkState == -1:
      link[curState] = 0
    else:
      let nextState = int(transitions[walkState * alphabetSize + charCode])
      if maxLen[walkState] + 1 == maxLen[nextState]:
        link[curState] = int32(nextState)
      else:
        let cloneState = stateCount
        stateCount += 1
        copyMem(
          addr transitions[cloneState * alphabetSize],
          addr transitions[nextState * alphabetSize],
          alphabetSize * sizeof(int32)
        )
        link[cloneState] = link[nextState]
        maxLen[cloneState] = maxLen[walkState] + 1
        occCount[cloneState] = 0
        bestMatch[cloneState] = 0
        while walkState != -1 and transitions[walkState * alphabetSize + charCode] == int32(nextState):
          transitions[walkState * alphabetSize + charCode] = int32(cloneState)
          walkState = int(link[walkState])
        link[nextState] = int32(cloneState)
        link[curState] = int32(cloneState)

    lastState = curState
```

`stateCount` stays strictly below `2 * secondLen`. The clone branch sets `occCount[cloneState] = 0` so suffixes are never double-counted. Total work is linear in `secondLen` times alphabet size `26`.

Counting sort orders all states by `maxLen` without comparison sorting.

```nim
  zeroMem(addr lenCounts[0], (secondLen + 1) * sizeof(int32))
  for stateIdx in 0 ..< stateCount:
    lenCounts[int(maxLen[stateIdx])] += 1
  for lenIdx in 1 .. secondLen:
    lenCounts[lenIdx] += lenCounts[lenIdx - 1]
  if sortedOrder.len < stateCount:
    sortedOrder.setLen(stateCount)
  for stateIdx in countdown(stateCount - 1, 0):
    let stateLen = int(maxLen[stateIdx])
    lenCounts[stateLen] -= 1
    sortedOrder[int(lenCounts[stateLen])] = int32(stateIdx)
```

Every parent has a strictly smaller `maxLen` than its child, so reversing `sortedOrder` visits children before parents. Cost is `O(secondLen)`.

The match loop streams the first string through the automaton and updates `bestMatch`.

```nim
  var scanState = 0
  var matchLen = 0
  for pos in firstStart ..< firstEnd:
    let charCode = int(inputData[pos]) - lowerCaseBase
    while scanState != 0 and transitions[scanState * alphabetSize + charCode] == 0:
      scanState = int(link[scanState])
      matchLen = int(maxLen[scanState])
    let nextState = int(transitions[scanState * alphabetSize + charCode])
    if nextState != 0:
      scanState = nextState
      matchLen += 1
      if int32(matchLen) > bestMatch[scanState]:
        bestMatch[scanState] = int32(matchLen)
    else:
      scanState = 0
      matchLen = 0
```

Falling back along `link` resets `matchLen` to `maxLen[scanState]` before trying the next edge. Each increase of `matchLen` is paid at most once per input letter, so total work is `O(firstLen)`.

One reverse pass propagates occurrence counts, propagates matches, and totals the answer.

```nim
  var matchCount = 0'i64
  let wantedOcc = int32(targetCount)
  for orderIdx in countdown(stateCount - 1, 1):
    let stateIdx = int(sortedOrder[orderIdx])
    let parentIdx = int(link[stateIdx])
    occCount[parentIdx] += occCount[stateIdx]
    let matched = bestMatch[stateIdx]
    if matched > 0:
      if parentIdx > 0 and maxLen[parentIdx] > bestMatch[parentIdx]:
        bestMatch[parentIdx] = maxLen[parentIdx]
      if occCount[stateIdx] == wantedOcc:
        matchCount += int64(matched - maxLen[parentIdx])

  return matchCount
```

Merging both propagations works because every child of `stateIdx` has already updated both `occCount[stateIdx]` and `bestMatch[stateIdx]`. Cost is `O(secondLen)`.

Buffered output writes answers in `256 KiB` blocks and flushes any remainder at the end.

```nim
    outputBuffer.add("Case #")
    outputBuffer.add($caseNum)
    outputBuffer.add(":\n")
    outputBuffer.add($answer)
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)

  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
```

Reusing `outputBuffer` with `setLen(0)` caps output memory at one block and avoids per-line flushes.

## Complexity

Let `F` be the first string length, `S` be the second string length, and `A = 26` be the alphabet size.

The table below gives the time and space cost of each phase.

| Phase | Time | Space |
|---|---|---|
| Bulk input read | `O(F + S)` | `O(F + S)` |
| Build automaton | `O(S * A)` | `O(S * A)` |
| Counting sort states | `O(S)` | `O(S)` |
| Scan first string | `O(F)` | `O(1)` |
| Reverse link pass | `O(S)` | `O(1)` |
| Buffered output | `O(T)` | `O(1)` |
| Total per case | `O(F + S * A)` | `O(S * A)` |

For `S <= 8,000`, the automaton holds at most `15,999` states and reuses its buffers across all test cases. A naive scan over all distinct substrings of the first string takes `O(F^2 * S)` time per case.
