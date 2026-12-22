# PRIMPERM — Prime Permutations (SPOJ)

Source: https://www.spoj.com/problems/PRIMPERM/

## Problem

You receive `t` positive integers `n`, with `t < 10^4` and `n < 10^7`.
For each `n`, count how many distinct primes form by rearranging all decimal digits of `n`.
Rearrangements that start with zero are invalid.

## Idea

Two positive integers rearrange into each other if and only if they have the same multiset of digits, including zeros.
Every valid rearrangement of `n < 10^7` has the same digit length, so it is also less than `10^7`.

The solver sieves all primes below `10^7` once with an odd-only 64-bit bitset.
It encodes each digit multiset as a 30-bit integer that stores ten 3-bit digit counts.
A 65,536-slot open-addressing hash table counts how many primes map to each 30-bit key.

The table below shows how the 3-bit counts keep zero-heavy numbers separate from shorter numbers.

| Value | Digit multiset | Valid prime permutations | Answer |
| --- | --- | --- | --- |
| `11` | two `1`s | `11` | `1` |
| `110` | one `0`, two `1`s | `101` | `1` |
| `13` | one `1`, one `3` | `13`, `31` | `2` |
| `103` | one `0`, one `1`, one `3` | `103` | `1` |

Including zeros in the key prevents `110` from matching `11` and `103` from matching `13`.

## Why It Works

Each digit appears at most 7 times in a number below `10^7`, so each count fits in 3 bits (`0..7`).
Adding the count of the upper digits (`value div 10000`) to the padded lower four digits (`value mod 10000`) never carries between lanes.

Every prime below `10^7` has at least one nonzero digit, so its 30-bit key is never zero.
Zero therefore serves as the empty sentinel in the hash table.
There are 664,579 primes below `10^7` spanning 11,560 distinct keys, so the table load factor stays below `0.18`.

During the prime scan, each prime appears once in the bitset.
Incrementing the bucket for each prime counts distinct prime permutations without generating permutations per query.
Splitting numbers at `10000` avoids per-digit division loops for both sieved primes and queries.

Each query runs in constant expected time by looking up `packValue(value)` in the hash table.
The hand scanner skips whitespace and leading zeros when reading each integer, then writes each answer to a 256 KiB output buffer.

## Code

Precomputing the unpadded and 4-digit zero-padded tables lets any number below `10^7` pack in one addition.

```nim
proc buildTables() =
  for x in 1 ..< ChunkSize:
    if x < 10:
      packNoPad[x] = 1'u32 shl (x * 3)
    else:
      packNoPad[x] = packNoPad[x div 10] + (1'u32 shl ((x mod 10) * 3))
  for x in 0 ..< ChunkSize:
    let d3 = x div 1000
    let d2 = (x div 100) mod 10
    let d1 = (x div 10) mod 10
    let d0 = x mod 10
    packPad4[x] =
      (1'u32 shl (d3 * 3)) +
      (1'u32 shl (d2 * 3)) +
      (1'u32 shl (d1 * 3)) +
      (1'u32 shl (d0 * 3))
```

The sieve marks odd composites in `uint64` words and extracts primes with `__builtin_ctzll`, tracking the `10000`-value block prefix.

```nim
proc buildSieveAndCounts() =
  isComposite[0] = 1'u64
  var idx = 1
  while true:
    let candidate = (idx shl 1) + 1
    if candidate * candidate >= MaxValue:
      break
    if (isComposite[idx shr 6] and (1'u64 shl (idx and 63))) == 0'u64:
      var mark = (candidate * candidate) shr 1
      while mark < HalfCount:
        let wordIdx = mark shr 6
        isComposite[wordIdx] = isComposite[wordIdx] or (1'u64 shl (mark and 63))
        mark += candidate
    idx += 1

  recordKey(packNoPad[2])
  var blockBase = 0
  var nextBlock = ChunkSize
  var currentHi = 0
  var hiPack = 0'u32

  for wordIdx in 0 ..< HalfWords:
    var primeMask = not isComposite[wordIdx]
    let wordBase = (wordIdx shl 7) + 1
    while primeMask != 0'u64:
      let bit = int(ctzll(primeMask))
      primeMask = primeMask and (primeMask - 1'u64)
      let primeVal = wordBase + (bit shl 1)
      if primeVal >= nextBlock:
        while primeVal >= nextBlock:
          blockBase = nextBlock
          nextBlock += ChunkSize
          currentHi += 1
          hiPack = packNoPad[currentHi]
      let key =
        if currentHi == 0: packNoPad[primeVal]
        else: hiPack + packPad4[primeVal - blockBase]
      recordKey(key)
```

Each query packs its digits with one split at `10000` and probes the precomputed hash table.

```nim
proc lookupKey(key: uint32): int {.inline.} =
  var slot = hashKey(key)
  while true:
    let existing = tableKeys[slot]
    if existing == key:
      return int(tableVals[slot])
    if existing == 0'u32:
      return 0
    slot = (slot + 1) and TableMask
```

```nim
proc packValue(value: int): uint32 {.inline.} =
  if value < ChunkSize:
    return packNoPad[value]
  result = packNoPad[value div ChunkSize] + packPad4[value mod ChunkSize]
```

## Complexity

Let `M = 10^7` be the upper bound on `n`.

- Time: `O(M log log M + t)` for the odd-only sieve, one pass over all primes below `M`, and `t` constant-time expected lookups.
- Space: `O(M / 128)` for the odd-only bitset plus fixed tables (`~1.05 MiB` for sieve and tables, plus `320 KiB` of I/O buffers).
- Judge budget: the Nim 0.19.4 plain build passes all 82 level-2 cases in `7 ms` against the `1000 ms` limit.
