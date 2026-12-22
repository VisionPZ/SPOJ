# MYQ2 — The Wild Wizard (SPOJ)

<https://www.spoj.com/problems/MYQ2/>

## Problem

You are given a sentence `s`, a modulus `m`, and a target remainder `k`. Every character has a fixed intensity value.

Lowercase letters `'a'..'z'` map to `1..26`. Uppercase letters `'A'..'Z'` map to `51..76`. Space `' '` maps to `32`.

The power of a non-empty contiguous substring `s[i..j]` is the sum of its intensities modulo `m`. Find the longest substring whose power equals `k`.

If several substrings tie for longest length, choose the smallest starting index `i`. Print `i length`, or `-1` if no match exists.

Input starts with the test case count `t`. Each case gives sentence `s` on one line and `m k` on the next line.

| Item | Bound |
|---|---|
| Test cases `t` | `1 <= t <= 100` |
| Sentence length `|s|` | `1 <= |s| <= 1,000,000` |
| Modulus `m` | `2 <= m <= 1,000,007` |
| Target power `k` | `0 <= k < m` |
| Judge limit | 1000 ms, 50000 B source, 1536 MB |

The sample case:

```
1
Hello World
10 7
```

```
0 7
```

## Idea

Store prefix sums of character intensities modulo `m`. Let `P[0] = 0` and `P[r]` be the sum of the first `r` characters modulo `m`. A substring `s[i..j]` has power `k` when `(P[j + 1] - P[i]) mod m == k`.

Rearrange that equation to `P[i] == (P[j + 1] - k) mod m`. At position `pos = j + 1`, the longest match uses the earliest index `i` with that remainder.

One fixed array `firstSeen` of size `1,000,008` maps each remainder to its earliest index. Each entry packs an 11-bit test stamp and a 21-bit prefix index into one `uint32`. Incrementing the stamp resets the table in `O(1)` per test case without clearing `4 MB` of memory every time.

## Why It Works

Four invariants make the single-pass scan exact.

1. **Non-empty check order.** The loop queries `needed` before inserting `curSum`. So when `k == 0`, position `pos` never matches itself.
2. **Earliest index preserved.** An entry in `firstSeen[r]` is written only when its stamp differs from `curStamp`. Later visits to remainder `r` leave the earliest index intact.
3. **Tie-breaking rule.** Because `pos` increases strictly, two matches of equal length always have `pos_2 - len > pos_1 - len`. Keeping only strict improvements `span > bestLen` preserves the smallest starting index `i`.
4. **Zero-division reduction.** Before scanning `s`, `fillModTable` reduces all 53 valid character intensities modulo `m`. Then `curSum + weight` stays below `2 * m`, so one subtraction keeps `curSum` in `0 ..< m`.

| Term | Meaning |
|---|---|
| `firstSeen[r]` | packed `(stamp shl 21) or index` for remainder `r` |
| `curStamp` | active test generation (`1..2046`, cleared on wrap) |
| `PosMask` | `0x1FFFFF'u32`, holds indices `0..2,097,151` |
| `modIntensity[b]` | intensity of ASCII byte `b` reduced modulo `m` |

## Code

**Input parsing and line boundaries.** Sentence `s` can contain leading, trailing, or all spaces, because `' '` has intensity `32`. Only empty `\r`/`\n` lines are skipped before reading `s`.

```nim
proc readSentence(firstByte: int): int =
  var length = 0
  if firstByte != 13:
    sentenceBuf[0] = uint8(firstByte)
    length = 1
  var done = false
  while not done:
    if inPos >= inEnd:
      fillInput()
      if inEnd == 0:
        break
    var idx = inPos
    let limit = inEnd
    while idx < limit:
      let b = inBuf[idx]
      inc idx
      if b == 10'u8:
        done = true
        break
      if b == 13'u8:
        continue
      if length >= sentenceBuf.len:
        sentenceBuf.setLen(sentenceBuf.len * 2)
      sentenceBuf[length] = b
      inc length
    inPos = idx
  return length
```

After `t` and after `m k`, `skipToNewline` discards trailing spaces and `\r` through `\n`. That stops trailing spaces on number lines from leaking into the next sentence.

**Modulo table setup.** Reduces space, lowercase letters, and uppercase letters modulo `m` once per case.

```nim
proc fillModTable(modulus: int) {.inline.} =
  var spaceVal = 32
  while spaceVal >= modulus:
    spaceVal -= modulus
  modIntensity[32] = spaceVal
  var lowerVal = 1
  while lowerVal >= modulus:
    lowerVal -= modulus
  for ch in 97 .. 122:
    modIntensity[ch] = lowerVal
    inc lowerVal
    if lowerVal == modulus:
      lowerVal = 0
  var upperVal = 51
  while upperVal >= modulus:
    upperVal -= modulus
  for ch in 65 .. 90:
    modIntensity[ch] = upperVal
    inc upperVal
    if upperVal == modulus:
      upperVal = 0
```

**Stamped prefix-sum scan.** Checks `needed` first, updates the best span, and writes `curSum` only if unseen in the current stamp.

```nim
proc solveCase(sentenceLen: int, modulus: int, targetPower: int) =
  fillModTable(modulus)
  inc stampCounter
  if stampCounter > MaxStamp:
    for idx in 0 ..< MaxModulus:
      firstSeen[idx] = 0'u32
    stampCounter = 1'u32
  let curStamp = stampCounter
  let stampTag = curStamp shl 21
  firstSeen[0] = stampTag
  var curSum = 0
  var bestStart = -1
  var bestLen = 0
  for idx in 0 ..< sentenceLen:
    let weight = modIntensity[int(sentenceBuf[idx])]
    curSum += weight
    if curSum >= modulus:
      curSum -= modulus
    var needed = curSum - targetPower
    if needed < 0:
      needed += modulus
    let prevEntry = firstSeen[needed]
    if (prevEntry shr 21) == curStamp:
      let startIdx = int(prevEntry and PosMask)
      let span = idx + 1 - startIdx
      if span > bestLen:
        bestLen = span
        bestStart = startIdx
    if (firstSeen[curSum] shr 21) != curStamp:
      firstSeen[curSum] = stampTag or uint32(idx + 1)
  writeAnswer(bestStart, bestLen)
```

Every `2046` test cases the table zeroes once, which cannot trigger during `t <= 100`.

## Complexity

Each character in a sentence runs constant work with no division.

| Phase | Time | Space |
|---|---|---|
| Input read | `O(input bytes)` | 256 KB buffer + 1 MB sentence |
| Modulo table fill | `O(1)` per case | 2 KB |
| Prefix-sum scan | `O(|s|)` per case | 4 MB stamped table |
| Output write | `O(t)` | 256 KB buffer |

| Measure | Big O |
|---|---|
| Time | `O(sum |s| + t)` |
| Space | `O(max |s| + max m)` |

Checking all pairs `(i, j)` takes `O(|s|^2)` time, which fails for `|s| = 1,000,000`. Clearing an `m`-entry array per case takes `O(t * m)` writes on short strings.
