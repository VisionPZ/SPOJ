# MCOCIR — Cocircular Points (SPOJ)

<https://www.spoj.com/problems/MCOCIR/>

## Problem

Given a set of points, find the largest subset that lies on one circle.

The input holds several test cases. Each case starts with N on its own line, then N lines with the integer coordinates X and Y. A line holding 0 ends the input, and the file may also end without it. For each case, print one integer: the size of the largest cocircular subset.

| Item | Bound |
|---|---|
| Points per case | 1 to 100 |
| Coordinates | -10000 to 10000 |
| Duplicate locations | none inside a case |
| Judge limit | 1 s, 1536 MB, 50000 B source |

The small N bound is what makes a cubic pass over all triples affordable.

The sample input:

```
7
-10 0
0 -10
10 0
0 10
-20 10
-10 20
-2 4
4
-10000 10000
10000 10000
10000 -10000
-10000 -9999
3
-1 0
0 0
1 0
0
```

The sample output:

```
5
3
2
```

## Idea

Three points that do not lie on a line fix exactly one circle, so every circle worth reporting is named by one of its triples.

Each triple votes for its circle, and a hash table tallies the votes. A circle that holds m points collects exactly C(m,3) = m(m-1)(m-2)/6 votes, so the tally converts back into a member count.

The cost of a vote is the whole game. A triple has a center (cx/d, cy/d) and a constant k/d, where d is twice the signed area. Two triples name the same circle exactly when the four integers (cx, cy, d, k) are proportional, so the vote needs a canonical form of that ratio. The gcd that reduces the four integers is the expensive part, so this program replaces it with arithmetic modulo the prime P = 2^31 - 1:

- the ratio becomes the triple of residues (cx·d⁻¹, cy·d⁻¹, k·d⁻¹) mod P;
- proportional integer vectors get identical residues, because d is invertible mod P;
- all inverses d⁻¹ of one test case come from a single batch inversion (one extended Euclid, then a few multiplications per triple);
- the residue triple is hashed into a flat open-addressing table, and a hit is confirmed by exact 128-bit cross multiplication of the stored representative, so a hash collision can never change the answer.

The analogy is a vote tally with a fast ballot check: the residue triple is the quick stamp on each ballot, and the exact product check is the signature verification for the rare ballots that carry the same stamp.

The naive alternative fixes a circle and tests every point against it. That is O(n^4) point checks, about 100 times more work at n = 100.

The takeaway: a projective fingerprint plus one exact check per hit makes each triple vote cheap without giving up exactness.

## Why It Works

1. Three collinear points have no circle, and `denominator` is zero for them, so those triples are dropped.
2. Three points off a line lie on exactly one circle, centered at `centerX`/`denominator`, `centerY`/`denominator`.
3. Two triples name the same circle exactly when their vectors (cx, cy, d, k) are proportional: the center ratio fixes (cx, cy, d) and the equation constant fixes the radius of that center.
4. For proportional vectors with positive d, the ratios cx/d, cy/d, k/d are equal as rationals, hence equal modulo every prime that does not divide d.
5. Every d of a legal case satisfies 1 ≤ d ≤ 2·(3·10⁴·2·10⁴) = 1.2·10⁹ < 2^31, and P = 2^31 - 1 is prime, so d is invertible mod P.
6. Batch inversion returns d⁻¹ for every triple: with prefix products p_i = d_0···d_{i-1}, one inverse of p_t gives d_i⁻¹ = p_i · (p_{i+1})⁻¹ going backwards.
7. A fingerprint hit is confirmed by (cx₁·d₂ = cx₂·d₁), (cy₁·d₂ = cy₂·d₁) and (k₁·d₂ = k₂·d₁) in 128-bit arithmetic, so two different circles are never merged even if their fingerprints collide.
8. A circle holding m points receives exactly C(m,3) triples, because each triple of its points is counted once.
9. C(m,3) grows strictly for m at least 3, so `pointsForTripleCount` maps the tally back to m without ambiguity.
10. Any two points lie on a circle, so a case with N at least 2 answers at least 2, and a single point answers 1.

The terms inside a vote:

| Term | Meaning |
|---|---|
| `denominator` | twice the signed triangle area |
| `centerX`, `centerY` | center numerators before normalisation |
| `equationConstant` | constant term that separates concentric circles |
| `invDen` | modular inverse of `denominator` |
| `kx`, `ky`, `kc` | projective residues of center and constant |
| `tripleCount` | votes collected by one circle |
| `circleSize` | m recovered from C(m,3) |

A script traced the square (0,0), (10,0), (0,10), (10,10) through the exact arithmetic:

```
points: [(0, 0), (10, 0), (0, 10), (10, 10)]
triple (0, 0) (10, 0) (0, 10): raw (1000, 1000, 200, 0)
triple (0, 0) (10, 0) (10, 10): raw (1000, 1000, 200, 0)
triple (0, 0) (0, 10) (10, 10): raw (1000, 1000, 200, 0)
triple (10, 0) (0, 10) (10, 10): raw (1000, 1000, 200, 0)
residues per triple: (5, 5, 0) mod P
counts per fingerprint: 4
count 4 = C(4,3) -> circle holds 4 points
```

All four triples reduce to the same projective residue, so the tally is 4 and the circle holds 4 members.

Concentric circles share a center, and only the constant separates them. The radius-5 circle through (3,4), (4,3), (-5,0) gets constant -25; the radius-25 circle through (7,24), (24,7), (-25,0) gets constant -625.

## Code

**Read all input once.** One buffer holds the whole stream.

```nim
var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'
```

Every later read is an index step, so no line costs a syscall. The loop stops at end of file.

**Integer scanner.** One pass over the digits of each number.

```nim
proc nextInt(): int =
  while scanPos < inputData.len and inputData[scanPos] != '-' and
      (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var sign = 1
  if scanPos < inputData.len and inputData[scanPos] == '-':
    sign = -1
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + int(inputData[scanPos]) - firstDigitValue
    inc scanPos
  sign * value
```

The sign branch keeps negative coordinates correct. `firstDigitValue` is 48, the code of the character '0'.

**Tally table.** Slot C(m,3) holds m.

```nim
var pointsForTripleCount = newSeq[int](maxTriples + 1)
for circleSize in 3..maxPoints:
  pointsForTripleCount[circleSize * (circleSize - 1) * (circleSize - 2) div 6] = circleSize
```

The reverse lookup is one array read per triple, and the table is built once at startup.

**Center of one triple.** The circumcenter formula in integers.

```nim
let denominator = 2 * (x1 * dy23 - x2 * dy13 + x3 * dy12)
if denominator == 0:
  continue
var centerX = n1 * dy23 - n2 * dy13 + n3 * dy12
var centerY = -n1 * dx23 + n2 * dx13 - n3 * dx12
```

A zero denominator means collinear points, and the triple is dropped. A negative denominator is flipped together with both center numerators. The largest product stays under 2^63.

**Batch inversion.** One inverse per case, then three multiplications per triple.

```nim
prefix[0] = 1
for index in 0..<rawLen:
  prefix[index + 1] = mm(prefix[index], uint64(rawDen[index]))
var invAll = modinv(prefix[rawLen])
for index in countdown(rawLen - 1, 0):
  let invDen = mm(invAll, prefix[index])
  invAll = mm(invAll, uint64(rawDen[index]))
```

`mm` is a multiplication modulo P = 2^31 - 1, folded with shifts and adds.

**Fingerprint and exact check.** Each triple stamps its projective residue, and a hit is verified.

```nim
let kx = mm(normMod(rawCx[index]), invDen)
let ky = mm(normMod(rawCy[index]), invDen)
let kc = mm(normMod(rawConst[index]), invDen)
var h = kx + (ky shl 31) + kc * 0x9E3779B97F4A7C15'u64
h = h xor (h shr 32)
```

On a slot whose stored fingerprint equals `h`, the stored representative triple is recomputed and compared with 128-bit products:

```nim
if same(mul128(rcx, den), mul128(cx, rden2)) and
    same(mul128(rcy, den), mul128(cy, rden2)) and
    same(mul128(rcon, den), mul128(con, rden2)):
  let tripleCount = int(keyCount[slot]) + 1
  keyCount[slot] = int32(tripleCount)
  let circleSize = pointsForTripleCount[tripleCount]
  if circleSize > bestCount:
    bestCount = circleSize
  break
```

The table is a flat power-of-two array of slots with linear probing. A per-case generation stamp marks live slots, so a new case resets the table in O(1) instead of clearing it.

**Buffered output.** Answers leave in 256 KiB blocks.

```nim
outputBuffer.add $bestCount
outputBuffer.add '\n'
if outputBuffer.len >= flushBlockBytes:
  stdout.write outputBuffer
  outputBuffer.setLen 0
```

The final write drains what is left, and the buffer is reused by length reset.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read input | O(total bytes) | O(total bytes) |
| One triple | O(1) | O(1) |
| Batch inversion | O(n³) multiplications + one extended Euclid | O(n³) |
| Hash tally | O(1) expected per triple | O(n³) slots |
| Exact check | O(1) per fingerprint hit | O(1) |
| Output | O(cases) | O(1) |

| Measure | Big O |
|---|---|
| Time per case | O(n³) expected |
| Space per case | O(n³) |

For n = 100 there are 161700 triples per case. The naive circle-by-circle check is O(n^4), which is why the triple tally wins; the modular fingerprint is what keeps each vote to a handful of multiplications instead of a gcd.
