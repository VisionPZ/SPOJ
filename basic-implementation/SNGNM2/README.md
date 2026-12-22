# SNGNM2 — Number Magic II (SPOJ)

https://www.spoj.com/problems/SNGNM2/

## Problem

Each positive integer `num` splits recursively around its truncated average digit until every piece has fewer than three digits. From the stored pieces, compute two single-digit digital roots `alpha` and `beta`, then report whether `alpha`, `beta`, and `|alpha - beta|` all appear as digits of `num`.

Each step starts with `new_num = avg`, where `avg = floor(sum_of_digits / digit_count)`. Reading `num` left to right, each digit greater than `avg` appends to the right end of `new_num`, while each digit at most `avg` prepends to the left end.

Split `new_num` by 1-based position into `odd_num` (positions 1, 3, 5, ...) and `eve_num` (positions 2, 4, 6, ...). Keep leading zeros so digit counts never drop; store any piece with fewer than three digits, and repeat on any piece with three or more digits.

Define `digit_sum(x)` by repeatedly summing base-10 digits until a single digit remains. Then `alpha = digit_sum(sum of stored pieces)` and `beta = digit_sum(sum of digit_sum of each stored piece)`.

The input starts with `t`, followed by `t` test cases; each test case gives `n`, then `n` lines each holding one integer `num`. Output one line per `num` formatted as `alpha beta yes` or `alpha beta no`.

This table lists the input bounds and judge limits.

| Item | Limit |
| --- | --- |
| Test cases `t` | `t < 101` |
| Numbers per case `n` | `n < 501` |
| Value of `num` | `9 < num < 10^101` (at most 101 digits) |
| Time limit | 0.100 s |
| Memory limit | 1536 MB |
| Source limit | 5000 B |

Up to `50,000` numbers can arrive in one run, with input near `5.1 MB`.

Sample input:

```text
1
1
9874
```

Sample output:

```text
5 5 no
```

## Idea

Think of sorting cards left or right of a marker card, then keeping only a running sum mod 9 of every card that ends up on the table.

Because `digit_sum` preserves residues modulo 9, `alpha` and `beta` are always equal, and `|alpha - beta|` is always `0`. We never need to form big stored numbers; we only sum the initial digits of `num` plus every inserted `avg` digit.

We simulate the splits with an iterative stack in flat byte arrays, partition digits branchlessly into `lBuf` and `rBuf`, replace integer division with reciprocal multiplication, and look up every 4-digit piece in a precomputed `10,000`-entry table. Naive string simulation allocates strings at every node and repeats base-10 conversions, which wastes time across `50,000` long inputs.

Tracking only digit sums and a 10-bit presence mask turns each 101-digit input into a fast flat array pass.

## Why It Works

1. Every non-negative integer satisfies `digit_sum(x) == x (mod 9)`, and `digit_sum(x) == 0` holds if and only if `x == 0`.
2. Summing both sides gives `sum(stored) == sum(digit_sum(stored)) (mod 9)`, so `alpha == beta` and `|alpha - beta| == 0` always hold.
3. Each split keeps every existing digit of the parent and adds one new digit `avg` into `new_num`.
4. By induction, the multiset of digits across all stored pieces equals the original digits of `num` union every `avg` created at internal steps.
5. Therefore, `total = initialDigitSum + sum(all avg)` gives `alpha = 0` when `total == 0`, and `alpha = ((total - 1) mod 9) + 1` otherwise.
6. Because `beta == alpha` and `|alpha - beta| == 0`, `num` is magic if and only if both `0` and `alpha` appear in `dMask`.
7. Placing `avg` at `lBuf[0]` and writing each digit to both `lBuf[lc]` and `rBuf[rc]` while advancing `rc` by `ord(d > avgByte)` and `lc` by `1 - ord(d > avgByte)` removes branch mispredictions on random digits.
8. A 3-digit piece splits into two 2-digit leaves, so it adds `floor(dSum / 3)` and stops; a 4-digit piece creates one 3-digit odd child, so `len4Tab` stores its entire remaining `avg` sum.
9. Precomputed reciprocals `ceil(2^22 / d)` compute `floor(s / d)` with one multiply and shift for every `d < 512` and `s <= 9d`.

This table defines the main terms used in the program.

| Term | Meaning |
| --- | --- |
| `dSum` | Sum of the input digits of `num` |
| `dMask` | 10-bit mask marking which digits `0..9` appear in `num` |
| `avg` | Truncated mean digit `floor(cSum / cLen)` for one node |
| `pool` | Flat byte buffer holding pending child slices during traversal |
| `lBuf`, `rBuf` | Two flat scratch buffers holding digits `<= avg` (with `avg` at `lBuf[0]`) and digits `> avg` |
| `len4Tab` | Table mapping a 4-digit piece to its two remaining `avg` values |

Each slice in `pool` uses at most `3 * length` bytes at peak depth, so `poolCap = 2048` fits inputs well past 101 digits.

This table traces the sample `9874`.

| Step | Piece | Sum | `avg` | `new_num` | `odd_num` | `eve_num` |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `9874` | 28 | 7 | `47798` | `478` | `79` |
| 2 | `478` | 19 | 6 | `4678` | `47` | `68` |

The stored pieces are `79`, `68`, and `47` (sum `194`, root `5`), matching `initialSum + avgSum = 28 + 7 + 6 = 41` (root `5`) and output `5 5 no`.

## Code

Fixed arrays and precomputed constants keep all data static and free of heap allocation.

```nim
const
  bufSize = 1 shl 18
  digitZero = 48
  poolCap = 2048
  splitCap = 512
  recipShift = 22
  thirdMul = 21846
  thirdShift = 16
  len4Count = 10000
  stackCap = 64
var
  inBuf, outBuf: array[bufSize, char]
  inPos, inLen, outPos: int
  pool: array[poolCap, uint8]
  lBuf, rBuf: array[splitCap, uint8]
  recip: array[splitCap, uint32]
  len4Tab: array[len4Count, uint8]
  stStart, stLen, stSum: array[stackCap, int]
```

Both I/O buffers allocate `256 KiB` (`1 shl 18` bytes).
`stackCap = 64` far exceeds the depth of at most 7 for 101-digit numbers.

`initTables` builds exact division reciprocals and fills `len4Tab` once before reading input.

```nim
proc initTables() =
  for d in 1 ..< splitCap: recip[d] = uint32(((1 shl recipShift) + d - 1) div d)
  var key = 0
  for d0 in 0..9:
    for d1 in 0..9:
      for d2 in 0..9:
        for d3 in 0..9:
          let avg = (d0 + d1 + d2 + d3) shr 2
          var lp, rp = 4
          lBuf[4] = uint8(avg)
          for v in [d0, d1, d2, d3]:
            if v > avg: inc rp; lBuf[rp] = uint8(v)
            else: dec lp; lBuf[lp] = uint8(v)
          let oSum = int(lBuf[lp]) + int(lBuf[lp+2]) + int(lBuf[lp+4])
          len4Tab[key] = uint8(avg + ((oSum * thirdMul) shr thirdShift))
          inc key
```

The `recip` formula avoids slow integer division inside the main loop.
Each `len4Tab` entry combines the 4-digit `avg` and its single 3-digit child `avg`.

Bulk input scanning reads chunks via `readBuffer` and parses each token directly into `pool`.

```nim
proc refill(): bool {.inline.} =
  inPos = 0
  inLen = readBuffer(stdin, addr inBuf[0], bufSize)
  inLen > 0
proc readDigits(dSum, dMask: var int): int =
  var pos = inPos; var lim = inLen
  while true:
    if pos >= lim:
      if not refill(): inPos = 0; return 0
      pos = 0; lim = inLen
    if inBuf[pos] > ' ': break
    inc pos
  var count, total, mask = 0
  while true:
    if pos >= lim:
      if not refill(): break
      pos = 0; lim = inLen
    let ch = inBuf[pos]
    if ch < '0' or ch > '9': break
    let d = ord(ch) - digitZero
    pool[count] = uint8(d); inc count
    total += d; mask = mask or (1 shl d); inc pos
  inPos = pos; dSum = total; dMask = mask; count
proc readInt(): int =
  var dSum, dMask = 0
  for i in 0 ..< readDigits(dSum, dMask): result = result * 10 + int(pool[i])
```

Skipping bytes `<= ' '` handles blank lines, tabs, spaces, and CRLF endings.
The digit loop stops cleanly at EOF even without a trailing newline.

Buffered output writes each line into `outBuf` and flushes before reaching the end.

```nim
proc flushOut() =
  if outPos > 0:
    discard writeBuffer(stdout, addr outBuf[0], outPos)
    outPos = 0
proc writeLine(alpha: int; magic: bool) =
  if outPos + 16 > bufSize: flushOut()
  let ch = char(digitZero + alpha)
  outBuf[outPos] = ch; outBuf[outPos + 1] = ' '
  outBuf[outPos + 2] = ch; outBuf[outPos + 3] = ' '; outPos += 4
  let word = if magic: "yes\n" else: "no\n"
  for i in 0 ..< word.len: outBuf[outPos + i] = word[i]
  outPos += word.len
```

Checking `outPos + 16 > bufSize` leaves space for the longest line (`8` bytes).
Each line prints identical `alpha` values for both `alpha` and `beta`.

`sumAvgs` traverses all internal pieces iteratively, splitting digits branchlessly into `lBuf` and `rBuf` before writing alternating positions into `pool`.

```nim
proc len4Lookup(off: int): int {.inline.} =
  int(len4Tab[int(pool[off]) * 1000 + int(pool[off + 1]) * 100 + int(pool[off + 2]) * 10 + int(pool[off + 3])])
proc pushChild(off, len, dSum: int; top, total: var int) {.inline.} =
  if len == 4: total += len4Lookup(off)
  elif len == 3: total += (dSum * thirdMul) shr thirdShift
  elif len > 4: stStart[top] = off; stLen[top] = len; stSum[top] = dSum; inc top
proc sumAvgs(length, digitSum: int): int =
  var top = 1
  stStart[0] = 0; stLen[0] = length; stSum[0] = digitSum
  while top > 0:
    dec top
    let cStart = stStart[top]; let cLen = stLen[top]; let cSum = stSum[top]
    if cSum == 0: continue
    let avg = int((uint32(cSum) * recip[cLen]) shr recipShift)
    result += avg
    let avgByte = uint8(avg)
    var lc = 1; var rc = 0
    lBuf[0] = avgByte
    let stopPos = cStart + cLen
    for idx in cStart ..< stopPos:
      let d = pool[idx]; let g = ord(d > avgByte)
      lBuf[lc] = d; rBuf[rc] = d; rc += g; lc += 1 - g
    let oddLen = (cLen + 2) shr 1
    let eveLen = (cLen + 1) shr 1
    let oPos = stopPos; let ePos = oPos + oddLen
    var oddSum, oi, ei = 0
    var lp = lc - 1
    while lp >= 1:
      let od = lBuf[lp]
      pool[oPos+oi] = od; pool[ePos+ei] = lBuf[lp-1]
      oddSum += int(od); inc oi; inc ei; lp -= 2
    var rp = 0
    if lp == 0:
      let od = lBuf[0]
      pool[oPos+oi] = od; oddSum += int(od); inc oi
      if rp < rc: pool[ePos+ei] = rBuf[rp]; inc ei; inc rp
    while rp + 1 < rc:
      let od = rBuf[rp]
      pool[oPos+oi] = od; pool[ePos+ei] = rBuf[rp+1]
      oddSum += int(od); inc oi; inc ei; rp += 2
    if rp < rc:
      let od = rBuf[rp]; pool[oPos+oi] = od; oddSum += int(od)
    pushChild(oPos, oddLen, oddSum, top, result)
    pushChild(ePos, eveLen, cSum + avg - oddSum, top, result)
```

Pushing `oPos` before `ePos` pops `ePos` first, so its children write past `ePos` without overwriting `oPos`.
The `cSum == 0` guard skips all-zero pieces immediately because all their future averages stay zero.

`main` initializes both tables, processes every number, checks the magic digit mask, and flushes output once at the end.

```nim
proc main() =
  initTables()
  for t in 0 ..< readInt():
    for j in 0 ..< readInt():
      var dSum, dMask = 0
      let length = readDigits(dSum, dMask)
      if length == 0: flushOut(); return
      let avgSum =
        if length == 4: len4Lookup(0)
        elif length == 3: (dSum * thirdMul) shr thirdShift
        elif length == 2: dSum shr 1
        elif length == 1: dSum
        else: sumAvgs(length, dSum)
      let total = dSum + avgSum
      let alpha = if total == 0: 0 else: ((total - 1) mod 9) + 1
      writeLine(alpha, ((dMask and 1) != 0) and ((dMask and (1 shl alpha)) != 0))
  flushOut()
main()
```

Short lengths `1..4` return directly without touching the stack.
Checking `(dMask and 1) != 0` verifies that `|alpha - beta| = 0` appears in `num`.

## Complexity

This table gives time and space per phase for a number with `L` digits.

| Phase | Time | Space |
| --- | --- | --- |
| Table setup (once) | `O(10^4)` | `O(10^4)` bytes |
| Input scan | `O(L)` | `O(1)` buffer |
| Split and sum pass | `O(L log L)` | `O(L)` flat pool |
| Output write | `O(1)` | `O(1)` buffer |
| Total per number | `O(L log L)` | `O(L)` |

With `L <= 101`, each number visits 99 internal nodes and touches roughly 550 digits after skipping 3- and 4-digit subtrees.
Across all `50,000` numbers, static buffers stay under `600 KiB`.

By contrast, building strings and converting every 2-digit stored piece to integers allocates objects at every node and spends most of its time in memory management.
