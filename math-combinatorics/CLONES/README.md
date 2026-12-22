# CLONES — Attack of the Clones (SPOJ)

Problem URL: https://www.spoj.com/problems/CLONES/

## Problem

You are given an arity `n` and `q` set expressions over four sets of `n`-input Boolean functions: `Z`, `P`, `D`, and `A`. Compute the exact number of functions in each described set, modulo `1000003`.

### Input

- Line 1 holds the integer arity `n`.
- Line 2 holds the integer query count `q`.
- Each of the next `q` lines holds one valid set expression using `Z`, `P`, `D`, `A`, `v`, `^`, `!`, `\`, `(`, and `)`.
- Here `v` is union, `^` is intersection, `!` is complement, and `\` is set difference.

### Output

Print one line per query containing the size of the resulting set modulo `1000003`.

This table lists the stated constraints and judge limits.

| Item | Value |
| --- | --- |
| Arity `n` | `1 <= n <= 100` |
| Queries `q` | `1 <= q <= 100` |
| Expression length | `<= 100` characters |
| Modulus | `1000003` |
| Time limit | `1000 ms` |
| Memory limit | `1536 MB` |
| Source limit | `50000 bytes` |

All parentheses bind tightest, `!` binds next, and `v`, `^`, `\` share equal left-to-right priority.

### Sample

Input:

```text
2
6
Z
Z^P
!A
!(AvP)^D
AvZvP\A
!A^(Z\(Dv!P))
```

Output:

```text
8
4
8
0
6
2
```

## Idea

Think of a four-circle Venn diagram cut into `16` disjoint tiles, one tile for each yes-or-no membership pattern across `Z`, `P`, `D`, and `A`. Once we compute the size of each tile, every query reduces to a 16-bit mask and a quick sum.

First, `computeAtomCounts` fills the exact size of all `16` subset intersections modulo `1000003` using repeated squaring and modular division by `2`. Then a four-pass inclusion-exclusion sweep converts those intersection sizes into the `16` disjoint tile sizes (atoms).

For each query, a recursive-descent parser turns the expression into one 16-bit integer mask with standard bitwise operations. Checking every function one by one is impossible because `2^(2^100)` dwarfs the number of atoms in the universe.

One small precomputation and one short mask walk answer every query immediately.

## Why It Works

1. Every Boolean function has a unique 4-bit membership mask across `Z` (bit `0`), `P` (bit `1`), `D` (bit `2`), and `A` (bit `3`). Those `16` atoms partition the entire space of `2^(2^n)` functions with zero overlap.
2. Since `n >= 1`, the all-zeros input and the all-ones input are distinct vectors. Fixing `f(0...0) = 0` or `f(1...1) = 1` removes one free bit each from the `2^n` input positions.
3. A self-dual function pairs each input `x` with its bitwise opposite `!x`, leaving `2^(n - 1)` free pairs. Fixing `f(0...0) = 0` automatically forces `f(1...1) = 1`, so `Z^D`, `P^D`, and `Z^P^D` all share the same count.
4. An affine function obeys `f(x) = c_0 XOR c_1*x_1 XOR ... XOR c_n*x_n` over `{0, 1}`, determined by `n + 1` binary coefficients. Zero-preservation forces `c_0 = 0`, one-preservation forces `c_0 XOR sum(c_i) = 1`, and self-duality forces `sum(c_i) = 1`.
5. For `n >= 1`, `sum(c_i) = 1` is a nontrivial linear equation, so each independent constraint cuts the affine count in half. Notice that `Z^P^A`, `Z^D^A`, `P^D^A`, and `Z^P^D^A` all enforce the same two equations and share size `2^(n - 1)`.
6. Repeated squaring builds `2^(2^n) mod 1000003` and `2^(2^(n - 1)) mod 1000003` in `n` steps without reducing exponents. Multiplying by `inverseOfTwo = 500002` divides cleanly by `2` because `2 * 500002 = 1000004 = 1 (mod 1000003)`.
7. Iterating `bitIndex` from `0` to `3` subtracts each superset count from its matching subset count. After all four passes, `atomCounts[mask]` holds the exact number of functions matching `mask` modulo `1000003`.
8. Evaluating set operators over 16-bit masks matches Boolean algebra exactly because atoms are disjoint. Union is `or`, intersection is `and`, complement is `(not x) and allAtomsMask`, and difference is `x and ((not y) and allAtomsMask)`.

This table gives the exact intersection count formula for every subset of the four sets when `n >= 1`.

| Subset | Constraint summary | Exact count |
| --- | --- | --- |
| Universe | No restriction | `2^(2^n)` |
| `Z` or `P` | One endpoint fixed | `2^(2^n - 1)` |
| `Z^P` | Both endpoints fixed | `2^(2^n - 2)` |
| `D` | Complementary pairs tied | `2^(2^(n - 1))` |
| `Z^D`, `P^D`, `Z^P^D` | One pair fixed | `2^(2^(n - 1) - 1)` |
| `A` | `n + 1` free coefficients | `2^(n + 1)` |
| `Z^A`, `P^A`, `D^A` | One linear equation | `2^n` |
| `Z^P^A`, `Z^D^A`, `P^D^A`, `Z^P^D^A` | Two independent linear equations | `2^(n - 1)` |

These four formulas cover all `16` subsets and prevent off-by-one errors on `n = 1`.

For the sample input `n = 2`, this table lists every intersection count and its resulting atom count after the four subtraction passes.

| Mask | Bits (`APDZ`) | Intersection | Intersection count | Atom count |
| --- | --- | --- | --- | --- |
| `0` | `0000` | Universe | `16` | `2` |
| `1` | `0001` | `Z` | `8` | `2` |
| `2` | `0010` | `P` | `8` | `2` |
| `3` | `0011` | `Z^P` | `4` | `2` |
| `4` | `0100` | `D` | `4` | `0` |
| `5` | `0101` | `Z^D` | `2` | `0` |
| `6` | `0110` | `P^D` | `2` | `0` |
| `7` | `0111` | `Z^P^D` | `2` | `0` |
| `8` | `1000` | `A` | `8` | `0` |
| `9` | `1001` | `Z^A` | `4` | `2` |
| `10` | `1010` | `P^A` | `4` | `2` |
| `11` | `1011` | `Z^P^A` | `2` | `0` |
| `12` | `1100` | `D^A` | `4` | `2` |
| `13` | `1101` | `Z^D^A` | `2` | `0` |
| `14` | `1110` | `P^D^A` | `2` | `0` |
| `15` | `1111` | `Z^P^D^A` | `2` | `2` |

The eight nonzero atoms each hold `2` functions, summing to `16` total binary functions.

For `n = 2`, the base masks are `Z = 0xAAAA`, `P = 0xCCCC`, `D = 0xF0F0`, and `A = 0xFF00`. This table traces every sample query from its mask to the printed sum.

| Query | Resulting mask | Nonzero atoms selected | Values summed | Answer |
| --- | --- | --- | --- | --- |
| `Z` | `0xAAAA` | `1, 3, 9, 15` | `2 + 2 + 2 + 2` | `8` |
| `Z^P` | `0x8888` | `3, 15` | `2 + 2` | `4` |
| `!A` | `0x00FF` | `0, 1, 2, 3` | `2 + 2 + 2 + 2` | `8` |
| `!(AvP)^D` | `0x0030` | none | `0` | `0` |
| `AvZvP\A` | `0x00EE` | `1, 2, 3` | `2 + 2 + 2` | `6` |
| `!A^(Z\(Dv!P))` | `0x0008` | `3` | `2` | `2` |

Notice how `AvZvP\A` groups left to right as `((A v Z) v P) \ A`, producing `6` instead of `14`.

## Code

Role: modular constants, bit positions, and precomputed base masks for the four sets.

```nim
const
  moduloValue: int64 = 1000003
  inverseOfTwo: int64 = 500002
  atomCount = 16
  allAtomsMask = (1 shl atomCount) - 1
  zeroPreservingBit = 0
  onePreservingBit = 1
  selfDualBit = 2
  affineBit = 3
  firstDigitValue = 48
  flushBlockBytes = 1 shl 18

proc buildCloneMask(bitPosition: int): int =
  result = 0
  for atomMask in 0..<atomCount:
    if (atomMask and (1 shl bitPosition)) != 0:
      result = result or (1 shl atomMask)

const
  zeroMask = buildCloneMask(zeroPreservingBit)
  oneMask = buildCloneMask(onePreservingBit)
  dualMask = buildCloneMask(selfDualBit)
  affineMask = buildCloneMask(affineBit)
```

`buildCloneMask` loops over all `16` atom indices once at compile time. Using `allAtomsMask` keeps bitwise complements inside the lower `16` bits.

Role: compute all `16` subset intersections and invert them into disjoint atom counts modulo `1000003`.

```nim
proc computeAtomCounts(arity: int): array[atomCount, int64] =
  var powerOfTwoPower: int64 = 2
  var previousPowerOfTwoPower: int64 = 2
  for step in 1..arity:
    previousPowerOfTwoPower = powerOfTwoPower
    powerOfTwoPower = (powerOfTwoPower * powerOfTwoPower) mod moduloValue
  let countAll = powerOfTwoPower
  let countOneFixed = (countAll * inverseOfTwo) mod moduloValue
  let countTwoFixed = (countOneFixed * inverseOfTwo) mod moduloValue
  let countSelfDual = previousPowerOfTwoPower
  let countSelfDualFixed = (countSelfDual * inverseOfTwo) mod moduloValue
  var linearCountMinusOne: int64 = 1
  for step in 1..(arity - 1):
    linearCountMinusOne = (linearCountMinusOne * 2) mod moduloValue
  let linearCount = (linearCountMinusOne * 2) mod moduloValue
  let linearCountPlusOne = (linearCount * 2) mod moduloValue
  for mask in 0..<atomCount:
    let needZero = (mask and (1 shl zeroPreservingBit)) != 0
    let needOne = (mask and (1 shl onePreservingBit)) != 0
    let needDual = (mask and (1 shl selfDualBit)) != 0
    let needAffine = (mask and (1 shl affineBit)) != 0
    if needAffine:
      if (needZero and needOne) or (needDual and (needZero or needOne)):
        result[mask] = linearCountMinusOne
      elif needZero or needOne or needDual:
        result[mask] = linearCount
      else:
        result[mask] = linearCountPlusOne
    elif needDual:
      if needZero or needOne:
        result[mask] = countSelfDualFixed
      else:
        result[mask] = countSelfDual
    else:
      if needZero and needOne:
        result[mask] = countTwoFixed
      elif needZero or needOne:
        result[mask] = countOneFixed
      else:
        result[mask] = countAll
  for bitIndex in 0..3:
    let bitMask = 1 shl bitIndex
    for mask in 0..<atomCount:
      if (mask and bitMask) == 0:
        var difference = result[mask] - result[mask or bitMask]
        if difference < 0:
          difference += moduloValue
        result[mask] = difference
```

Squaring runs `arity` times, keeping `previousPowerOfTwoPower` equal to `2^(2^(arity - 1))` even when `arity = 1`. The four subtraction passes run `64` constant steps and wrap negatives back into `[0, moduloValue - 1]`.

Role: parse integers and expressions into 16-bit masks with exact precedence and left-to-right binary operators.

```nim
proc parseExpression(buffer: string, scanPos: var int): int

proc parseUnary(buffer: string, scanPos: var int): int =
  skipLineSpaces(buffer, scanPos)
  if scanPos >= buffer.len:
    return 0
  let symbol = buffer[scanPos]
  if symbol == '!':
    inc scanPos
    return (not parseUnary(buffer, scanPos)) and allAtomsMask
  elif symbol == '(':
    inc scanPos
    let innerMask = parseExpression(buffer, scanPos)
    skipLineSpaces(buffer, scanPos)
    if scanPos < buffer.len and buffer[scanPos] == ')':
      inc scanPos
    return innerMask
  else:
    inc scanPos
    case symbol
    of 'Z':
      return zeroMask
    of 'P':
      return oneMask
    of 'D':
      return dualMask
    of 'A':
      return affineMask
    else:
      return 0

proc parseExpression(buffer: string, scanPos: var int): int =
  var leftMask = parseUnary(buffer, scanPos)
  let totalLen = buffer.len
  while scanPos < totalLen:
    skipLineSpaces(buffer, scanPos)
    if scanPos >= totalLen:
      break
    let opSymbol = buffer[scanPos]
    if opSymbol == 'v':
      inc scanPos
      leftMask = leftMask or parseUnary(buffer, scanPos)
    elif opSymbol == '^':
      inc scanPos
      leftMask = leftMask and parseUnary(buffer, scanPos)
    elif opSymbol == '\\':
      inc scanPos
      let rightMask = parseUnary(buffer, scanPos)
      leftMask = leftMask and ((not rightMask) and allAtomsMask)
    else:
      break
  return leftMask
```

Calling `parseUnary` for the right operand of `v`, `^`, and `\` forces left-to-right grouping and keeps `!` higher priority. Skipping only horizontal spaces stops each expression cleanly at its line ending.

Role: read all input once, sum selected atom counts per query, and flush buffered output blocks.

```nim
proc solve() =
  var inputData = ""
  var currentLine = ""
  while readLine(stdin, currentLine):
    inputData.add(currentLine)
    inputData.add('\n')
  var scanPos = 0
  let arity = nextInt(inputData, scanPos)
  let queryCount = nextInt(inputData, scanPos)
  let atomCounts = computeAtomCounts(arity)
  var outputBuffer = ""
  for queryIndex in 0..<queryCount:
    skipAnyWhitespace(inputData, scanPos)
    let resultMask = parseExpression(inputData, scanPos)
    var totalCount: int64 = 0
    for atomMask in 0..<atomCount:
      if (resultMask and (1 shl atomMask)) != 0:
        totalCount += atomCounts[atomMask]
        if totalCount >= moduloValue:
          totalCount -= moduloValue
    outputBuffer.add($totalCount)
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)
```

`computeAtomCounts` runs once before the query loop, and each query loops over exactly `16` fixed atom indices. The output buffer flushes in `256 KiB` blocks and once after the loop ends.

## Complexity

Let `n` be the arity, `q` be the number of queries, and `L` be the maximum expression length. This table breaks down time and space by phase.

| Phase | Time | Space |
| --- | --- | --- |
| Read input buffer | `O(q * L)` | `O(q * L)` |
| Precompute `16` atom counts | `O(n)` | `O(1)` |
| Parse and sum all queries | `O(q * L)` | `O(L)` call stack |
| Write output buffer | `O(q)` | `O(q)` capped at `256 KiB` |
| Total | `O(n + q * L)` | `O(q * L)` |

Enumerating all Boolean functions directly takes `O(2^(2^n))` time, which explodes past `n = 5`. With `n <= 100`, `q <= 100`, and `L <= 100`, the mask method performs only a few thousand operations total.
