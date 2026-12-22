# BTCODE_C — Fun With Inequalities (SPOJ)

https://www.spoj.com/problems/BTCODE_C/

## Problem

You receive `n` inequalities over a non-negative integer `x`. Find the largest number of inequalities that hold at once, and find the smallest non-negative `x` that reaches that count.

Input starts with `n` on the first line. Each following line holds type `ti` and bound `vi`. Types `1`, `2`, `3`, and `4` encode `>`, `<`, `=`, and `!=`.

Output the maximum satisfied count and the minimum non-negative `x`, separated by one space.

This table lists the problem constraints and judge limits.

| Item | Limit |
| :--- | :--- |
| Inequalities `n` | `1 <= n <= 100000` |
| Type `ti` | `1 <= ti <= 4` |
| Bound `vi` | `1 <= vi <= 10^18` |
| Variable `x` | Non-negative integer |
| Time limit | `0.407s` |
| Memory limit | `1536MB` |
| Source cap | `50000B` |

The large `vi` range forces the solution to jump between change points instead of scanning every integer.

Sample input:

```text
4
1 10
2 9
3 7
4 4
```

Sample output:

```text
3 7
```

## Idea

Think of walking along a number line while counters click up and down only at boundary posts. Between any two posts, the satisfied count stays flat.

This algorithm is a **coordinate sweep line** (a left-to-right pass over sorted change points). Each inequality adds at most two events, so the pass runs in `O(n log_B n)` time with an 11-bit radix sort over packed 64-bit events. Testing every integer directly fails because `vi` reaches `10^18`.

Only the left endpoint of each flat segment can win the minimum-`x` tie, so scanning sorted events finds the exact answer.

## Why It Works

1. Every inequality is piecewise constant on non-negative integers and changes only at `vi` or `vi + 1`.
2. Any point `x = 0` starts with `baseCount`, counting every inequality that holds at zero before any positive event fires.
3. Packing `(position shl 1) or deltaBit` keeps both the coordinate and its `+1` or `-1` sign in one `uint64`.
4. Bounds up to `10^18` keep `position <= 10^18 + 1 < 2^60`, so shifting left by one fits inside 61 bits with no overflow.
5. Applying every event at the same `position` before updating `bestCount` guarantees accurate counts when intervals meet.
6. Updating `bestValue` only on strict `currentCount > bestCount` keeps the smallest `x` whenever two segments tie.

This table converts each inequality type into its starting contribution at `x = 0` and its events at positive coordinates.

| Type | Meaning | Effect at `x = 0` | Events `(pos, delta)` |
| :--- | :--- | :--- | :--- |
| `1` | `x > v` | `0` | `(v + 1, +1)` |
| `2` | `x < v` | `+1` | `(v, -1)` |
| `3` | `x = v` | `0` | `(v, +1)`, `(v + 1, -1)` |
| `4` | `x != v` | `+1` | `(v, -1)`, `(v + 1, +1)` |

These four rules handle every positive `vi`, while the code also guards `vi <= 0`.

This table traces the sample (`1 10`, `2 9`, `3 7`, `4 4`) where `baseCount = 2` from `x < 9` and `x != 4`.

| Position `x` | Deltas applied | `currentCount` | `bestCount` | `bestValue` |
| :--- | :--- | :--- | :--- | :--- |
| `0` (start) | none | `2` | `2` | `0` |
| `4` | `-1` | `1` | `2` | `0` |
| `5` | `+1` | `2` | `2` | `0` |
| `7` | `+1` | `3` | `3` | `7` |
| `8` | `-1` | `2` | `3` | `7` |
| `9` | `-1` | `1` | `3` | `7` |
| `11` | `+1` | `2` | `3` | `7` |

The sweep finishes with `3 7`, matching the sample output.

## Code

Bulk input reader — fills one growing string buffer with `readBuffer` to avoid per-line overhead (`O(totalBytes)`).

```nim
proc readAllInput(): string =
  var capacity = readChunkBytes
  var totalBytes = 0
  result = newString(capacity)
  while true:
    let available = capacity - totalBytes
    let gotBytes = stdin.readBuffer(addr result[totalBytes], available)
    if gotBytes <= 0:
      break
    totalBytes += gotBytes
    if totalBytes == capacity:
      capacity = capacity shl 1
      result.setLen(capacity)
  result.setLen(totalBytes)
```

Hand integer scanner — skips whitespace bytes, reads an optional `-`, and accumulates one 64-bit integer with zero allocations (`O(digits)`).

```nim
proc readInt64(inputData: string, scanPos: var int): int64 =
  let totalLen = inputData.len
  while scanPos < totalLen and uint8(inputData[scanPos]) <= spaceByte:
    inc scanPos
  var negative = false
  if scanPos < totalLen and uint8(inputData[scanPos]) == minusByte:
    negative = true
    inc scanPos
  var value = 0'i64
  while scanPos < totalLen:
    let digitByte = uint8(inputData[scanPos])
    if digitByte < zeroDigitByte or digitByte > nineDigitByte:
      break
    value = value * 10'i64 + int64(digitByte - zeroDigitByte)
    inc scanPos
  if negative:
    return -value
  return value
```

Radix sort — sorts up to `2n` packed `uint64` events using 11-bit buckets and stops early once upper bits vanish (`O(eventCount)` per pass).

```nim
proc sortEvents(events: var seq[uint64], eventCount: int, maxEvent: uint64) =
  if eventCount <= 1:
    return
  var scratch = newSeq[uint64](eventCount)
  var counts = newSeq[int](radixBuckets)
  var shift = 0
  while shift < 64 and (maxEvent shr shift) != 0'u64:
    zeroMem(addr counts[0], radixBuckets * sizeof(int))
    for i in 0 ..< eventCount:
      let bucket = int((events[i] shr shift) and radixMask)
      inc counts[bucket]
    var prefix = 0
    for bucket in 0 ..< radixBuckets:
      let bucketCount = counts[bucket]
      counts[bucket] = prefix
      prefix += bucketCount
    for i in 0 ..< eventCount:
      let packedEvent = events[i]
      let bucket = int((packedEvent shr shift) and radixMask)
      scratch[counts[bucket]] = packedEvent
      inc counts[bucket]
    swap(events, scratch)
    shift += radixBits
```

Event encoding — tracks `baseCount` at `x = 0` and packs each positive change point with its sign in bit `0` (`O(n)`).

```nim
  for i in 0 ..< inequalityCount:
    let kind = int(readInt64(inputData, scanPos))
    let rhsValue = readInt64(inputData, scanPos)
    if kind == typeGreater:
      if rhsValue < 0'i64:
        inc baseCount
      else:
        let packed = (uint64(rhsValue + 1'i64) shl 1) or 1'u64
        events[eventCount] = packed
        if packed > maxEvent:
          maxEvent = packed
        inc eventCount
    elif kind == typeLess:
      if rhsValue > 0'i64:
        inc baseCount
        let packed = uint64(rhsValue) shl 1
        events[eventCount] = packed
        if packed > maxEvent:
          maxEvent = packed
        inc eventCount
    elif kind == typeEqual:
      if rhsValue == 0'i64:
        inc baseCount
        let packed = 1'u64 shl 1
        events[eventCount] = packed
        if packed > maxEvent:
          maxEvent = packed
        inc eventCount
      elif rhsValue > 0'i64:
        let enterEvent = (uint64(rhsValue) shl 1) or 1'u64
        let exitEvent = uint64(rhsValue + 1'i64) shl 1
        events[eventCount] = enterEvent
        inc eventCount
        events[eventCount] = exitEvent
        if exitEvent > maxEvent:
          maxEvent = exitEvent
        inc eventCount
    elif kind == typeNotEqual:
      if rhsValue < 0'i64:
        inc baseCount
      elif rhsValue == 0'i64:
        let packed = (1'u64 shl 1) or 1'u64
        events[eventCount] = packed
        if packed > maxEvent:
          maxEvent = packed
        inc eventCount
      else:
        inc baseCount
        let leaveEvent = uint64(rhsValue) shl 1
        let rejoinEvent = (uint64(rhsValue + 1'i64) shl 1) or 1'u64
        events[eventCount] = leaveEvent
        inc eventCount
        events[eventCount] = rejoinEvent
        if rejoinEvent > maxEvent:
          maxEvent = rejoinEvent
        inc eventCount
```

Sweep pass — groups every event at equal `position` before checking strict `currentCount > bestCount` to keep the minimum `x` (`O(eventCount)`).

```nim
  var currentCount = baseCount
  var bestCount = baseCount
  var bestValue = 0'i64
  var eventIndex = 0
  while eventIndex < eventCount:
    let position = int64(events[eventIndex] shr 1)
    while eventIndex < eventCount and int64(events[eventIndex] shr 1) == position:
      if (events[eventIndex] and 1'u64) != 0'u64:
        inc currentCount
      else:
        dec currentCount
      inc eventIndex
    if currentCount > bestCount:
      bestCount = currentCount
      bestValue = position
```

## Complexity

Let `n` be the inequality count and `p <= 6` be the number of 11-bit radix passes needed for the largest packed event.

This table breaks down time and space across each phase.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Bulk read and parse | `O(n)` | `O(totalBytes)` |
| Build packed events | `O(n)` | `O(n)` |
| Radix sort (11-bit, `p <= 6`) | `O(p * n)` | `O(n)` |
| Grouped sweep line | `O(n)` | `O(1)` |
| Write answer | `O(1)` | `O(1)` fixed buffer |
| **Total** | **`O(p * n)`** | **`O(n + totalBytes)`** |

With at most `2n` events and `vi <= 10^18`, memory holds about two `1.6 MB` arrays plus input bytes. A naive scan over every integer from `0` to `10^18 + 1` takes `O(n * maxV)` time and never finishes.

The packed radix sweep turns a `10^18` search space into one linear-factor pass over at most `200000` events.
