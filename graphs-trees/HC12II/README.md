# HC12II — Security (SPOJ)

<https://www.spoj.com/problems/HC12II/>

## Problem

You are given two masked strings `k1` and `k2` of equal length, each split into `m` equal sections over `{a, b, c, d, e, f, ?}`. Find the lexicographically smallest unmasked string `k` over `{a, b, c, d, e, f}` that matches `k1` directly and matches `k2` after some permutation of its `m` sections, or report `IMPOSSIBLE`.

Input starts with `T`, the number of test cases. Each test case holds `m`, then `k1`, then `k2` on separate lines. Output `Case #i: ` (1-indexed) followed by the smallest valid key or `IMPOSSIBLE`.

This table lists the problem constraints and judge limits.

| Item | Bound |
| :--- | :--- |
| Test cases `T` | `T <= 20` |
| Key length | `1 <= |k1| = |k2| <= 100` |
| Sections `m` | `1 <= m <= 50`, `m` divides `|k1|` |
| Alphabet | `{a, b, c, d, e, f, ?}` |
| Time limit | `1 s` |
| Memory limit | `1536 MB` |
| Source limit | `5000 B` |

The small section count `m <= 50` and key length `<= 100` allow repeated matching checks while fitting comfortably under the `5000 B` source cap.

Sample input:

```text
5
2
abcd
c?ab
3
ab?c?c
ac?c??
3
ab?c?c
aabbdd
2
aa
bb
2
abcd
cdab
```

Sample output:

```text
Case #1: abcd
Case #2: abacac
Case #3: IMPOSSIBLE
Case #4: IMPOSSIBLE
Case #5: abcd
```

## Idea

Solving this problem works like pairing puzzle pieces across two rows before painting blank tiles from left to right. A valid key exists whenever every section of `k1` can pair one-to-one with a compatible section of `k2` (a perfect bipartite matching).

First, run Kuhn's augmenting-path matching on the section compatibility grid to test feasibility. Then scan `k1` left to right and fill each `?` with the smallest letter from `a` to `f` that keeps a perfect matching alive, reusing the current pairing in `O(1)` when the partner already accepts that letter and running one Kuhn DFS otherwise. A naive search tries up to `6^100` fillings or `50!` permutations, which cannot finish.

The matching equivalence turns a huge permutation-and-wildcard search into a short greedy pass.

## Why It Works

1. Two sections are compatible when no position holds two different fixed letters. If a perfect matching pairs each section `i` of `k1` with section `p[i]` of `k2`, every position can pick a valid letter without conflicts.
2. Conversely, any valid key `k` with permutation `p` forces section `i` of `k1` and section `p[i]` of `k2` to be compatible. Thus a partial `k1` extends to a full solution if and only if its compatibility graph has a perfect matching.
3. Filling `?` positions from left to right guarantees the lexicographically smallest answer because we lock the earliest possible letter whenever the remaining suffix stays feasible.
4. When testing a candidate letter `cand` at position `pos` in section `leftIdx`, only edges leaving `leftIdx` can disappear. No new edges appear.
5. If the current partner `partner = matchLeft[leftIdx]` accepts `cand`, the existing matching remains valid with no search.
6. If `partner` rejects `cand`, removing the single edge `(leftIdx, partner)` leaves `leftIdx` as the only unmatched left node. One Kuhn DFS from `leftIdx` finds a replacement perfect matching if and only if one exists, and leaves `matchLeft` and `matchRight` untouched on failure.
7. Once a letter is accepted, the program updates row `leftIdx` of `compat` so incompatible pairs stay blocked for all later positions.

This table defines the key variables and arrays.

| Name | Meaning |
| :--- | :--- |
| `secCount`, `secLen` | Number of sections `m` and characters per section `|k1| / m` |
| `compat[i][j]` | Whether section `i` of `k1` currently matches section `j` of `k2` |
| `matchLeft[i]`, `matchRight[j]` | Current one-to-one pairing between `k1` and `k2` sections |
| `seenStamp`, `stamp` | Visit timestamp array avoiding clears before each DFS |
| `blockedLeft`, `targetOff`, `targetChar` | Temporary edge filter while testing one candidate letter |

These five pieces keep every case self-contained in static arrays with zero per-case heap growth.

This trace follows sample case 2 (`m = 3`, `k1 = ab?c?c`, `k2 = ac?c??`).

```text
m=3, l=2, k1=ab?c?c, k2=ac?c??
s1: ['ab', '?c', '?c'] s2: ['ac', '?c', '??']
  compat[0]: [2]
  compat[1]: [0, 1, 2]
  compat[2]: [0, 1, 2]
initial matchLeft: [2, 1, 0]
pos 2 (sec 1, off 0): try a -> fast-path keeps partner 1 (?c)
pos 4 (sec 2, off 0): try a -> fast-path keeps partner 0 (ac)
result: abacac
```

Both `?` slots accept `a` on the first try and produce `abacac`, matching the sample output.

## Code

**State and constants.** Static arrays and byte constants keep matching fast and source size compact.

```nim
{.push checks: off.}
{.passC: "-O3".}

const maxSec = 50
const flushBytes = 1 shl 18
const chunkBytes = 1 shl 16
const spaceByte = 32
const digitZero = 48
const digitNine = 57

var compat: array[maxSec, array[maxSec, bool]]
var matchLeft: array[maxSec, int]
var matchRight: array[maxSec, int]
var seenStamp: array[maxSec, int]
var stamp = 0
var keyOne = newStringOfCap(128)
var keyTwo = newStringOfCap(128)
var secCount = 0
var secLen = 0
```

`maxSec` matches the `m <= 50` constraint so `compat` uses only `2500` bytes. Reusing `keyOne` and `keyTwo` across cases avoids repeated allocations. Setup runs in `O(1)`.

**Input reader and hand scanner.** Bulk reads and byte-level scanning handle arbitrary whitespace, `CRLF`, and missing trailing newlines.

```nim
proc readAllInput(): string =
  var inData = newStringOfCap(chunkBytes)
  var chunk = newString(chunkBytes)
  while true:
    let got = readBuffer(stdin, addr(chunk[0]), chunkBytes)
    if got <= 0: break
    let prev = inData.len
    inData.setLen(prev + got)
    copyMem(addr(inData[prev]), addr(chunk[0]), got)
  inData

proc skipSpaces(inData: string, scanPos: var int) =
  while scanPos < inData.len and int(inData[scanPos]) <= spaceByte:
    inc scanPos

proc readNextInt(inData: string, scanPos: var int): int =
  skipSpaces(inData, scanPos)
  var value = 0
  while scanPos < inData.len:
    let code = int(inData[scanPos])
    if code < digitZero or code > digitNine: break
    value = value * 10 + (code - digitZero)
    inc scanPos
  value

proc readNextToken(inData: string, scanPos: var int, target: var string) =
  skipSpaces(inData, scanPos)
  target.setLen 0
  while scanPos < inData.len and int(inData[scanPos]) > spaceByte:
    target.add inData[scanPos]
    inc scanPos
```

`readBuffer` pulls stdin in `64 KiB` blocks into one buffer. Checking `<= spaceByte` skips spaces, tabs, `\r`, and `\n` uniformly. Scanning runs in `O(input bytes)`.

**Augmenting path DFS.** One routine powers both the initial matching and single-letter re-augmentation.

```nim
proc tryAugment(leftIdx, blockedLeft, targetOff: int, targetChar: char): bool =
  for rightIdx in 0 ..< secCount:
    if seenStamp[rightIdx] == stamp or not compat[leftIdx][rightIdx]:
      continue
    if leftIdx == blockedLeft:
      let otherChar = keyTwo[rightIdx * secLen + targetOff]
      if otherChar != '?' and otherChar != targetChar:
        continue
    seenStamp[rightIdx] = stamp
    if matchRight[rightIdx] < 0 or
       tryAugment(matchRight[rightIdx], blockedLeft, targetOff, targetChar):
      matchRight[rightIdx] = leftIdx
      matchLeft[leftIdx] = rightIdx
      return true
  false
```

Passing `blockedLeft = -1` disables the filter during the initial pass. When a call returns `false`, it never modifies `matchLeft` or `matchRight`. Each DFS visits at most `m` right nodes and checks at most `m^2` pairs.

**Case solver.** Build compatibility, match once, then lock each `?` from left to right.

```nim
proc solveCase(): bool =
  secLen = keyOne.len div secCount
  stamp = 0
  for leftIdx in 0 ..< secCount:
    matchLeft[leftIdx] = -1
    matchRight[leftIdx] = -1
    seenStamp[leftIdx] = 0
    let leftBase = leftIdx * secLen
    for rightIdx in 0 ..< secCount:
      let rightBase = rightIdx * secLen
      var ok = true
      for off in 0 ..< secLen:
        let chOne = keyOne[leftBase + off]
        let chTwo = keyTwo[rightBase + off]
        if chOne != '?' and chTwo != '?' and chOne != chTwo:
          ok = false
          break
      compat[leftIdx][rightIdx] = ok
  for leftIdx in 0 ..< secCount:
    inc stamp
    if not tryAugment(leftIdx, -1, 0, '?'):
      return false
  for pos in 0 ..< keyOne.len:
    if keyOne[pos] != '?': continue
    let leftIdx = pos div secLen
    let off = pos mod secLen
    let partner = matchLeft[leftIdx]
    let partnerChar = keyTwo[partner * secLen + off]
    for cand in 'a' .. 'f':
      var ok = partnerChar == '?' or partnerChar == cand
      if not ok:
        matchLeft[leftIdx] = -1
        matchRight[partner] = -1
        inc stamp
        if tryAugment(leftIdx, leftIdx, off, cand):
          ok = true
        else:
          matchLeft[leftIdx] = partner
          matchRight[partner] = leftIdx
      if ok:
        keyOne[pos] = cand
        for rightIdx in 0 ..< secCount:
          let otherChar = keyTwo[rightIdx * secLen + off]
          if otherChar != '?' and otherChar != cand:
            compat[leftIdx][rightIdx] = false
        break
  true
```

Resetting `stamp` and `seenStamp` per case guarantees zero leaked state. Updating `compat[leftIdx]` after every accepted letter preserves feasibility even on the `O(1)` fast path. One case runs in `O(m^2 * l + |k1| * |Sigma| * m^2)`.

**Driver and buffered output.** Format each numbered case into one `256 KiB` output buffer and flush once at the end.

```nim
proc main() =
  let inData = readAllInput()
  var scanPos = 0
  let testCount = readNextInt(inData, scanPos)
  var outBuf = newStringOfCap(flushBytes + 128)
  for caseNum in 1 .. testCount:
    secCount = readNextInt(inData, scanPos)
    readNextToken(inData, scanPos, keyOne)
    readNextToken(inData, scanPos, keyTwo)
    outBuf.add "Case #"
    outBuf.add $caseNum
    outBuf.add ": "
    outBuf.add(if solveCase(): keyOne else: "IMPOSSIBLE")
    outBuf.add '\n'
    if outBuf.len >= flushBytes:
      stdout.write outBuf
      outBuf.setLen 0
  if outBuf.len > 0:
    stdout.write outBuf

main()
```

Appending `"Case #"`, `$caseNum`, and `": "` directly avoids intermediate concatenated strings. The final flush ensures small outputs are always written. Output cost is linear in output bytes.

## Complexity

Let `L = |k1| = m * l` and `Sigma = 6` (the alphabet size). This table lists cost per phase for one test case.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input read | `O(input bytes)` | `O(input bytes)` |
| Compatibility grid | `O(m^2 * l) = O(m * L)` | `O(m^2)` |
| Initial matching | `O(m^3)` | `O(m)` |
| Greedy filling | `O(L * Sigma * m^2)` | `O(1)` extra |
| Output buffering | `O(output bytes)` | `O(256 KiB)` |

Because `m <= 50` and `L <= 100`, even the worst case does a few hundred thousand simple array operations.

This table summarizes the total asymptotic bounds across `T` test cases.

| Measure | Big O |
| :--- | :--- |
| Time | `O(T * (m^3 + L * Sigma * m^2))` |
| Space | `O(m^2 + input bytes + 256 KiB)` |

A brute-force search tries `O(m! * Sigma^L)` states, which explodes far beyond the judge limit. Incremental Kuhn matching solves every legal input cleanly within the time limit.
