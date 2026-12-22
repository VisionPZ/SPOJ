# NWERC11G — Smoking gun (SPOJ)

<https://www.spoj.com/problems/NWERC11G/>

## Problem

People stand at fixed integer coordinates on a flat plane, and some of them fire one shot each.
Witnesses report which shot they heard before another, and the program must deduce the firing order of the shooters.

Each test case gives `n` people with unique letter names and positions `(x, y)`, plus `m` hearing reports.
Each report says `S1 heard S2 firing before S3`, where `S2` and `S3` differ.

Anyone never named as `S2` or `S3` never fired and acts only as a witness.
Output the unique shooter order separated by single spaces, `UNKNOWN` for multiple valid orders, or `IMPOSSIBLE` for no valid order.

The bounds from the statement:

| Item | Bound |
|---|---|
| Test cases | at most 100 |
| People `n` | `2 <= n <= 100` |
| Observations `m` | `1 <= m <= 1000` |
| Coordinates `x, y` | `0 <= x, y <= 1,000,000` |
| Name length | 1 to 20 ASCII letters |
| Tolerance | distance errors below `10^-7` do not flip the answer |
| Judge limit | 1000 ms, 50000 B source cap |

The combined `T * n^3 <= 10^8` bound and ~8.7 MB max input drive the design.

The sample case:

```
3
4 2
BillyTheKid 0 0
Andy 10 0
John 19 0
Larry 20 0
Andy heard BillyTheKid firing before John
Larry heard John firing before BillyTheKid
2 2
Andy 0 0
Beate 0 1
Andy heard Beate firing before Andy
Beate heard Andy firing before Beate
3 1
Andy 0 0
Beate 0 1
Charles 1 3
Beate heard Andy firing before Charles
```

```
BillyTheKid John
IMPOSSIBLE
UNKNOWN
```

## Idea

Each report turns into a strict arrow between two shooters, like a ledger of time gaps along a trail.
Rescale every firing time by the speed of sound (`340` meters per second) so times live in meters.
Running Floyd-Warshall on the `k` shooters tightens every pair gap in `O(k^3)` time per test case.

Checking only direct negative reports fails when positive and negative reports combine across multiple hops.
All-pairs shortest paths catch every chained contradiction and every chained forced ordering at once.

## Why It Works

1. Witness `w` hearing `a` before `b` means `T_a + dist(w, a) < T_b + dist(w, b)`.
2. Rewriting gives `T_a - T_b < dist(w, b) - dist(w, a)`, so each report adds a strict edge `a -> b`.
3. A system of strict inequalities has a real solution if and only if no cycle has weight at most `0`.
4. After Floyd-Warshall, any diagonal entry `dist[src][src] <= 0.0` proves a non-positive cycle exists, so the answer is `IMPOSSIBLE`.
5. When feasible, `a` must fire before `b` in every valid solution if and only if `dist[a][b] <= 0.0`.
6. If any pair `(a, b)` has neither `dist[a][b] <= 0.0` nor `dist[b][a] <= 0.0`, both orders work, so output `UNKNOWN`.
7. Otherwise every pair is ordered without cycles, so counting forced predecessors assigns each shooter a unique index.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `T_u` | firing time of shooter `u` multiplied by `340` |
| `dist(w, u)` | Euclidean distance between witness `w` and person `u` |
| `dist[a][b]` | tightest strict upper bound on `T_a - T_b` |
| `HalfInf` | `5e19`, safely above all valid path sums |
| `beforeCount[u]` | number of shooters forced to fire before shooter `u` |

Each term maps directly from geometry to a graph weight.

A script-traced worked example from `gen.py`:

```
Edges from sample case 1:
  Andy: BillyTheKid -> John weight = 9.0 - 10.0 = -1.0
  Larry: John -> BillyTheKid weight = 20.0 - 1.0 = 19.0
Cycle sum BillyTheKid -> John -> BillyTheKid = -1.0 + 19.0 = 18.0 > 0 (feasible)
Forced edge BillyTheKid -> John (-1.0 <= 0) => BillyTheKid John
```

The cycle stays positive, and the negative edge forces `BillyTheKid John`.

## Code

**Open-addressing name table.** Stores each person name as a slice inside the input buffer and hashes bytes with FNV-1a.

```nim
proc sliceHash(startPos: int; length: int): uint32 {.inline.} =
  var h: uint32 = 2166136261'u32
  for idx in 0 ..< length:
    h = (h xor uint32(ord(inputData[startPos + idx]))) * 16777619'u32
  result = h

proc sliceEqual(startA: int; lenA: int; startB: int; lenB: int): bool {.inline.} =
  if lenA != lenB:
    return false
  for idx in 0 ..< lenA:
    if inputData[startA + idx] != inputData[startB + idx]:
      return false
  result = true

proc insertPerson(personIdx: int; startPos: int; length: int) =
  var slot = int(sliceHash(startPos, length) and uint32(HashMask))
  while hashStamp[slot] == curStamp:
    slot = (slot + 1) and HashMask
  hashStamp[slot] = curStamp
  hashPerson[slot] = personIdx

proc findPerson(startPos: int; length: int): int =
  var slot = int(sliceHash(startPos, length) and uint32(HashMask))
  while hashStamp[slot] == curStamp:
    let personIdx = hashPerson[slot]
    if sliceEqual(nameStart[personIdx], nameLen[personIdx], startPos, length):
      return personIdx
    slot = (slot + 1) and HashMask
  result = -1
```

Incrementing `curStamp` resets all `512` slots in constant time per case.
Avoiding string copies keeps lookup cost proportional to name length (at most 20 bytes).

**Strict constraint build and distance.** Converts each observation into the tightest upper bound between two shooters.

```nim
proc pointDist(ax, ay, bx, by: int64): float64 {.inline.} =
  let dx = ax - bx
  let dy = ay - by
  sqrt(float64(dx * dx + dy * dy))
```

Using `int64` prevents 32-bit overflow because `dx * dx + dy * dy` reaches `2 * 10^12`.
Non-shooters never receive a shooter index, keeping `shooterCount` as small as possible.

**Floyd-Warshall with cycle guard.** Relaxes all pairs over shooters and stops as soon as any diagonal turns non-positive.

```nim
  var impossible = false
  for pivot in 0 ..< shooterCount:
    let pivotRow = pivot * MaxPeople
    for src in 0 ..< shooterCount:
      let srcRow = src * MaxPeople
      let dSrcPivot = dist[srcRow + pivot]
      if dSrcPivot < HalfInf:
        for dst in 0 ..< shooterCount:
          let dPivotDst = dist[pivotRow + dst]
          if dPivotDst < HalfInf:
            let cand = dSrcPivot + dPivotDst
            let cell = srcRow + dst
            if cand < dist[cell]:
              dist[cell] = cand
        if dist[srcRow + src] <= 0.0:
          impossible = true
          break
    if impossible:
      break
```

Guarding with `HalfInf` stops unreachable values from shifting when combined with negative edges.
Checking `dist[srcRow + src] <= 0.0` catches contradictions before negative weights double across iterations.

**Uniqueness check and ordering.** Confirms every shooter pair is ordered and places each shooter by predecessor count.

```nim
  for idx in 0 ..< shooterCount:
    beforeCount[idx] = 0

  var unknown = false
  for a in 0 ..< shooterCount:
    let rowA = a * MaxPeople
    for b in a + 1 ..< shooterCount:
      let aBeforeB = dist[rowA + b] <= 0.0
      let bBeforeA = dist[b * MaxPeople + a] <= 0.0
      if not aBeforeB and not bBeforeA:
        unknown = true
        break
      if aBeforeB:
        inc beforeCount[b]
      else:
        inc beforeCount[a]
    if unknown:
      break

  if unknown:
    writeLiteral("UNKNOWN\n")
    return

  for idx in 0 ..< shooterCount:
    order[beforeCount[idx]] = shooterPerson[idx]
```

No pair can have both directions non-positive after the cycle check succeeds.
When no pair is incomparable, `beforeCount` forms an exact permutation of `0 ..< shooterCount`.

## Complexity

Let `k <= n` denote the number of shooters in one test case.

| Phase | Time | Space |
|---|---|---|
| Input read | one pass over input bytes | input bytes |
| Name insert and lookup | `O(n + m)` times name length | `O(n)` plus `512`-slot table |
| Edge construction | `O(m)` | `O(k^2)` matrix |
| Floyd-Warshall | `O(k^3)` | `O(k^2)` |
| Order recovery | `O(k^2)` | `O(k)` |
| Output write | one buffered write per `256 KiB` block | `256 KiB` buffer |

Floyd-Warshall dominates per-case runtime, and the input buffer dominates total memory.

The overall asymptotic bounds:

| Measure | Big O |
|---|---|
| Time | `O(m + k^3)` per case |
| Space | `O(n^2)` working state plus input size |

Testing all `k!` permutations grows explosively past `k = 12`, whereas Floyd-Warshall handles `k = 100` cleanly.
