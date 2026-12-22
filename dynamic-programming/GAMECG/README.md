# GAMECG — GAME (SPOJ)

https://www.spoj.com/problems/GAMECG/

## Problem

Each line asks how many distinct unordered teams of size `M` exist among `N` students, which is the binomial coefficient `C(N, M)`. Print `C(N, M) mod 1300031` and report whether the exact count exceeds `1300030`.

Input contains zero or more lines until end of file. Each line gives two integers `N` and `M` with `1 <= M <= N <= 10^6`.

For each line, print two lines. The first line holds `C(N, M) mod 1300031`. The second line holds `Exceeds` when `C(N, M) > 1300030`, or `Does not exceed` otherwise.

The table lists the statement bounds and judge limits.

| Parameter | Constraint |
| --- | --- |
| Students `N` | `1 <= N <= 10^6` |
| Team size `M` | `1 <= M <= N` |
| Modulus `P` | `1300031` (prime) |
| Threshold | `Exceeds` iff `C(N, M) > 1300030` |
| Time / Memory / Source | `1 s` / `1536 MB` / `50000 B` |

Every valid `N` stays strictly below `1300031`, so `N!` is never divisible by the modulus.

Sample input:

```text
3 1
140 60
15 8
```

Sample output:

```text
3
Does not exceed
207865
Exceeds
6435
Does not exceed
```

## Idea

Think of printing a lookup sheet of running products once instead of multiplying from scratch for every customer. Precompute `factorials` and `inverseFactorials` modulo `1300031` up to the largest `N` in the input, and build a tiny threshold table `minStudentsToExceed` for small team sizes. Each query then finishes in `O(1)` time with two multiplications and one comparison.

A naive loop multiplies up to `M` terms per line and recomputes big integers, which wastes work across thousands of lines. One shared table answers every line in constant time.

## Why It Works

1. Prime `1300031` exceeds `N <= 10^6`, so every `idx!` has a modular inverse (a value multiplying back to `1 mod P`).
2. Fermat's little theorem gives `inverseFactorials[maxStudents] = factorials[maxStudents]^(P - 2) mod P` using one binary exponentiation (`modularPower`).
3. Walking backward with `inverseFactorials[idx] = inverseFactorials[idx + 1] * (idx + 1) mod P` fills every earlier inverse in one linear pass.
4. For any line, `C(N, M) mod P = factorials[N] * inverseFactorials[M] * inverseFactorials[N - M] mod P`, keeping each product in `int64` to avoid overflow.
5. Symmetry sets `smallerSize = min(M, N - M)`, so `C(N, M)` grows strictly as `N` increases for any fixed positive `smallerSize`.
6. Once `smallerSize` reaches `12`, `C(24, 12) = 2704156 >= 1300031`, so every legal pair with `smallerSize >= 12` always prints `Exceeds`.
7. For `smallerSize` from `1` to `11`, the startup loop stores the smallest `N` whose exact `C(N, smallerSize)` reaches `1300031` inside `minStudentsToExceed`.
8. The statement prints `1300030` for `Exceeds` and `1300031` for `Does not exceed`. For integers, `C(N, M) > 1300030` equals `C(N, M) >= 1300031`.

The table maps each key quantity in the solution to its role.

| Term | Meaning |
| --- | --- |
| `factorials[idx]` | `idx! mod 1300031` for `0 <= idx <= maxStudents` |
| `inverseFactorials[idx]` | `(idx!)^(-1) mod 1300031` computed in one backward pass |
| `smallerSize` | `min(teamSize, totalStudents - teamSize)` using binomial symmetry |
| `minStudentsToExceed[k]` | Smallest `N` such that `C(N, k) >= 1300031` |
| `alwaysExceedSize` | First `k` (`12`) where `C(2k, k) >= 1300031` |

Every formula term fits inside 64-bit signed arithmetic without arbitrary-precision integers.

The table traces the sample lines and one exact threshold pair using the lookup values.

| Input `(N, M)` | `smallerSize` | Lookup Calculation | Remainder | Limit Check |
| --- | --- | --- | --- | --- |
| `(3, 1)` | `1` | `6 * 1 * 650016 mod 1300031` | `3` | `3 < 1300031` (`Does not exceed`) |
| `(140, 60)` | `60` | `140! * inv(60!) * inv(80!) mod 1300031` | `207865` | `60 >= 12` (`Exceeds`) |
| `(15, 8)` | `7` | `485751 * 612904 * 1003139 mod 1300031` | `6435` | `15 < 29` (`Does not exceed`) |
| `(1612, 2)` | `2` | exact `C(1612, 2) = 1298466` | `1298466` | `1612 < 1613` (`Does not exceed`) |
| `(1613, 2)` | `2` | exact `C(1613, 2) = 1300078` | `47` | `1613 >= 1613` (`Exceeds`) |

The threshold table separates `1612` from `1613` at `k = 2` without evaluating any large product per query.

## Code

Binary exponentiation computes the modular inverse of `factorials[maxStudents]` in logarithmic steps.

```nim
proc modularPower(baseValue, exponentValue: int64): int64 =
  var base = baseValue mod modulus64
  var exponent = exponentValue
  var powerResult = 1'i64
  while exponent > 0:
    if (exponent and 1) == 1:
      powerResult = (powerResult * base) mod modulus64
    base = (base * base) mod modulus64
    exponent = exponent shr 1
  powerResult
```

The loop runs at most `21` iterations because `modulus64 - 2 < 2^21`. Every intermediate product stays under `1.7 * 10^12`, safely inside `int64`.

Chunked input reading loads all standard input into one string before scanning integer pairs by index.

```nim
proc readAllInput(): string =
  var buffer = newStringOfCap(1 shl 20)
  var chunk = newString(readChunkBytes)
  while true:
    let readCount = readBuffer(stdin, addr chunk[0], readChunkBytes)
    if readCount <= 0:
      break
    let previousLen = buffer.len
    buffer.setLen(previousLen + readCount)
    copyMem(addr buffer[previousLen], addr chunk[0], readCount)
  buffer
```

Reading `readChunkBytes` (`64 KiB`) blocks avoids per-line overhead and handles missing trailing newlines at end of file.

The factorial and threshold setup builds both tables once after finding `maxStudents`.

```nim
  var factorials = newSeq[int32](maxStudents + 1)
  var inverseFactorials = newSeq[int32](maxStudents + 1)
  factorials[0] = 1
  for idx in 1 .. maxStudents:
    factorials[idx] = int32((int64(factorials[idx - 1]) * int64(idx)) mod modulus64)
  inverseFactorials[maxStudents] = int32(modularPower(int64(factorials[maxStudents]), modulus64 - 2'i64))
  for idx in countdown(maxStudents - 1, 0):
    inverseFactorials[idx] = int32((int64(inverseFactorials[idx + 1]) * int64(idx + 1)) mod modulus64)

  var minStudentsToExceed: array[maxTableTeams, int]
  minStudentsToExceed[1] = int(exceedCap)
  var alwaysExceedSize = maxTableTeams
  for smallTeamSize in 2 ..< maxTableTeams:
    var binomialValue = 1'i64
    var students = smallTeamSize
    while binomialValue < exceedCap:
      inc students
      binomialValue = (binomialValue * int64(students)) div int64(students - smallTeamSize)
    minStudentsToExceed[smallTeamSize] = students
    if students <= 2 * smallTeamSize:
      alwaysExceedSize = smallTeamSize
      break
```

Stopping when `students <= 2 * smallTeamSize` finds `alwaysExceedSize = 12` automatically without hardcoding it. The `int32` tables use `8` bytes per index up to `maxStudents`, not a fixed `10^6` allocation on small inputs.

The query loop computes the modular value and exact limit flag in constant time, flushing output in `256 KiB` blocks.

```nim
  var outputBuffer = newStringOfCap(flushBlockBytes + 64)
  let queryCount = studentCounts.len
  for queryIdx in 0 ..< queryCount:
    let totalStudents = int(studentCounts[queryIdx])
    let teamSize = int(teamSizes[queryIdx])
    let complementSize = totalStudents - teamSize
    let numeratorPart = int64(factorials[totalStudents])
    let inverseTeam = int64(inverseFactorials[teamSize])
    let inverseComplement = int64(inverseFactorials[complementSize])
    let remainder = int32(((numeratorPart * inverseTeam) mod modulus64 * inverseComplement) mod modulus64)
    let smallerSize = if teamSize < complementSize: teamSize else: complementSize
    let exceedsLimit =
      if smallerSize == 0: false
      elif smallerSize >= alwaysExceedSize: true
      else: totalStudents >= minStudentsToExceed[smallerSize]
    outputBuffer.add($remainder)
    if exceedsLimit:
      outputBuffer.add(exceedsLine)
    else:
      outputBuffer.add(withinLine)
    flushBuffer(outputBuffer, false)
  flushBuffer(outputBuffer, true)
```

Taking `mod modulus64` after each multiplication avoids overflow while keeping the query body branch-light. The final `flushBuffer(outputBuffer, true)` writes any trailing bytes left under `flushBlockBytes`.

## Complexity

The table summarizes time and space costs for `Q` lines, maximum student count `N_max <= 10^6`, and modulus `P = 1300031`.

| Phase | Time | Space |
| --- | --- | --- |
| Read and scan `Q` pairs | `O(input bytes)` | `O(input bytes + Q)` |
| Build `factorials` and `inverseFactorials` | `O(N_max + log P)` | `O(N_max)` |
| Build `minStudentsToExceed` | `O(1)` | `O(1)` |
| Answer `Q` queries and write output | `O(Q)` | `O(flushBlockBytes)` |
| Total | `O(N_max + Q + log P)` | `O(N_max + Q)` |

The threshold loop touches fewer than `2000` iterations total because `minStudentsToExceed[2] = 1613` and all later entries shrink rapidly.

A naive per-line calculation takes `O(Q * N_max)` time, whereas shared precomputation cuts total work to one linear pass plus `O(1)` per query.
