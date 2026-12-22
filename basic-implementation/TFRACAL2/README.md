# TFRACAL2 - Fractions Calculator (SPOJ)

https://www.spoj.com/problems/TFRACAL2/

## Problem

Each test case lists variable definitions built from positive fractions and postfix expressions (Reverse Polish Notation, where operators follow operands).
Every variable is defined once and appears after its last use on the right side of any earlier equation.
Evaluate every variable as an exact reduced fraction and print the variables in lexicographic order.

Input contains 1000 test cases, each starting with `case i`.
Every following line is either `var=numerator/denominator` or `var=onp`, where `var` uses letters `{a, c, g, t}` and operators are `+`, `*`, and `/`.
For each case, print `case i Y` followed by lines of the form `var N D`, where `gcd(N, D) = 1`.

This table summarizes the problem format and judge limits.

| Item | Value |
| --- | --- |
| Test cases | 1000 cases (`case i`) |
| Variable alphabet | `{a, c, g, t}` |
| Operators | `+`, `*`, `/` in postfix form |
| Number digits | Positive integers (`1-9` digits) |
| Time limit | 6000 ms |
| Source limit | 50000 bytes |
| Memory limit | 1536 MB |

All intermediate fractions stay strictly positive because the input omits zero and subtraction.

Sample input:

```
case 1
c=_g_a/_cg_g/*
cg=_a_ct_a++
g=_a_a/_ct*
ct=_a_a*
a=2/2
case 2
t=_ct_ta*_ta*
ta=_c_a_a**
c=_ct_a+
ct=_a_a+_a_a*+
a=2/4
case 3
c=_t_cg_cg//
t=_g_g+_cg_g**
cg=_g_ct/
ct=_g_g/
g=6/71
case 4
g=_tt_tt_gt+*
t=_gt_tt*_tt/
gt=_tt_tt+_a_a*/
a=_tt_tt_tt/*
tt=2/62
case 5
c=_cc_t*
ca=_a_a/_a/
a=_cc_cc_t*+
cc=_t_t_t/*
t=76/13
```

Sample output:

```
case 1 Y
a 1 1
c 3 1
cg 3 1
ct 1 1
g 1 1
case 2 Y
a 1 2
c 7 4
ct 5 4
t 245 1024
ta 7 16
case 3 Y
c 432 357911
cg 6 71
ct 1 1
g 6 71
t 432 357911
case 4 Y
a 1 31
g 1923 961
gt 62 1
t 62 1
tt 1 31
case 5 Y
a 6764 169
c 5776 169
ca 169 6764
cc 76 13
t 76 13
```

## Idea

Think of reducing fractions like canceling matching cards before shuffling two decks together.
The program reads each case into a 4-way trie (a prefix tree with branches `a`, `c`, `g`, `t`) and evaluates equations from bottom to top.
Exact arbitrary-precision integers in base `10^9` use Karatsuba multiplication, Knuth division, and Lehmer GCD (greatest common divisor) with cross-cancellation on every operation.

Walking equations in reverse avoids building a dependency graph.
Cross-canceling before multiplying keeps numerators and denominators as small as possible, while naive unreduced arithmetic blows up exponentially.

## Why It Works

1. Every definition follows its last use, so scanning `eqCount - 1` down to `0` evaluates all operands before each expression needs them.
2. In `fracMul`, dividing `left.num` and `right.den` by `crossOne`, and `right.num` and `left.den` by `crossTwo`, guarantees a reduced product.
3. In `fracAdd`, factoring out `denGcd = gcd(left.den, right.den)` leaves only `gcd(sumNum, denGcd)` to cancel instead of a full product GCD.
4. Division reuses `fracMul` with the inverted right operand, and returns `1/1` directly when both operands match.
5. Storing variables in a 4-way trie prevents hash collisions. An iterative depth-first walk prints them in exact lexicographic order.
6. Using base `10^9` keeps each limb product below `10^18 < 2^64` and makes decimal parsing and printing linear.
7. Lehmer GCD reduces large equal-length limb pairs using a `2x2` integer matrix in `int64`, avoiding most full multi-limb divisions.

This table lists the main fraction and big-integer quantities.

| Name | Role |
| --- | --- |
| `LimbBaseU64` | Base `10^9` per `uint32` limb (9 decimal digits) |
| `KaratsubaThreshold` | Limb count (`32`) where multiplication switches to Karatsuba |
| `denGcd` | Greatest common divisor of the two denominators in `fracAdd` |
| `crossOne`, `crossTwo` | Cross-cancellation factors in `fracMul` |
| `trieNodes` | 4-way prefix tree storing variable IDs in sorted order |
| `FlushBlockBytes` | Output flush threshold (`1 shl 18` bytes) |

All values remain positive and normalized with no trailing zero limbs, and zero uses an empty limb slice.

Worked trace on sample `case 2` in bottom-to-top order:

- `a = 2/4` reduces to `1/2`.
- `ct = _a_a+_a_a*+` gives `(1/2 + 1/2) + (1/2 * 1/2) = 5/4`.
- `c = _ct_a+` gives `5/4 + 1/2 = 7/4`.
- `ta = _c_a_a**` gives `7/4 * (1/2 * 1/2) = 7/16`.
- `t = _ct_ta*_ta*` gives `(5/4 * 7/16) * 7/16 = 245/1024`.

## Code

Cross-canceling fraction addition keeps GCD inputs small:

```nim
proc fracAdd(left: Fraction, right: Fraction): Fraction =
  if isZero(left.num):
    return right
  if isZero(right.num):
    return left
  if sameBig(left.den, right.den):
    let sumNum = bigAdd(left.num, right.num)
    return makeReducedFrac(sumNum, left.den)
  let denGcd = bigGcd(left.den, right.den)
  if isOne(denGcd):
    let sumNum = bigAdd(bigMul(left.num, right.den), bigMul(right.num, left.den))
    let newDen = bigMul(left.den, right.den)
    return Fraction(num: sumNum, den: newDen)
  let leftDenPart = bigDivExact(left.den, denGcd)
  let rightDenPart = bigDivExact(right.den, denGcd)
  let sumNum = bigAdd(bigMul(left.num, rightDenPart), bigMul(right.num, leftDenPart))
  let cancelGcd = bigGcd(sumNum, denGcd)
  if isOne(cancelGcd):
    return Fraction(num: sumNum, den: bigMul(leftDenPart, right.den))
  let finalNum = bigDivExact(sumNum, cancelGcd)
  let reducedGcd = bigDivExact(denGcd, cancelGcd)
  let finalDen = bigMul(bigMul(leftDenPart, rightDenPart), reducedGcd)
  return Fraction(num: finalNum, den: finalDen)
```

`fracAdd` computes `cancelGcd` against `denGcd` instead of the full denominator product.
This avoids one large GCD when denominators share few factors.

Cross-canceling fraction multiplication produces reduced results without a final GCD:

```nim
proc fracMul(left: Fraction, right: Fraction): Fraction =
  if isZero(left.num) or isZero(right.num):
    return Fraction(num: makeZero(), den: makeOne())
  if sameFrac(left, Fraction(num: makeOne(), den: makeOne())):
    return right
  if sameFrac(right, Fraction(num: makeOne(), den: makeOne())):
    return left
  let crossOne = bigGcd(left.num, right.den)
  let crossTwo = bigGcd(right.num, left.den)
  let leftNum = bigDivExact(left.num, crossOne)
  let rightDen = bigDivExact(right.den, crossOne)
  let rightNum = bigDivExact(right.num, crossTwo)
  let leftDen = bigDivExact(left.den, crossTwo)
  return Fraction(num: bigMul(leftNum, rightNum), den: bigMul(leftDen, rightDen))
```

`fracMul` cancels both diagonals before multiplying.
The final product is guaranteed to be in lowest terms and keeps intermediate limbs small.

Postfix evaluation uses an explicit stack and preserves operand order for division:

```nim
proc evalEquation(eq: Equation): Fraction =
  let exprStart = eq.exprStart
  let exprEnd = eq.exprEnd
  if inputData[exprStart] != '_':
    var slashPos = exprStart
    while slashPos < exprEnd and inputData[slashPos] != '/':
      inc slashPos
    let numVal = parseBigSlice(exprStart, slashPos)
    let denVal = parseBigSlice(slashPos + 1, exprEnd)
    return makeReducedFrac(numVal, denVal)
  evalStack.setLen(0)
  var pos = exprStart
  while pos < exprEnd:
    let ch = inputData[pos]
    if ch == '_':
      inc pos
      let nameStart = pos
      while pos < exprEnd and inputData[pos] != '_' and inputData[pos] != '+' and inputData[pos] != '*' and inputData[pos] != '/':
        inc pos
      let varId = lookupTrieVar(nameStart, pos - nameStart)
      evalStack.add(values[varId])
    else:
      let topIdx = evalStack.len - 1
      let rhsVal = evalStack[topIdx]
      let lhsVal = evalStack[topIdx - 1]
      if ch == '+':
        evalStack[topIdx - 1] = fracAdd(lhsVal, rhsVal)
      elif ch == '*':
        evalStack[topIdx - 1] = fracMul(lhsVal, rhsVal)
      else:
        evalStack[topIdx - 1] = fracDiv(lhsVal, rhsVal)
      evalStack.setLen(topIdx)
      inc pos
  return evalStack[0]
```

`evalEquation` handles deep postfix chains with zero call-stack recursion.
Reading `rhsVal` from `topIdx` and `lhsVal` from `topIdx - 1` keeps non-commutative division exact.

Iterative trie traversal outputs variables in lexicographic order:

```nim
proc emitTrieSorted(rootIdx: int) =
  dfsStack.setLen(0)
  dfsStack.add((rootIdx, 0))
  while dfsStack.len > 0:
    let frameIdx = dfsStack.len - 1
    let nodeIdx = dfsStack[frameIdx].nodeIdx
    let branch = dfsStack[frameIdx].nextBranch
    if branch == 0:
      let varId = trieNodes[nodeIdx].varId
      if varId >= 0:
        let eq = equations[varId]
        for offset in 0 ..< eq.nameLen:
          outputBuffer.add(inputData[eq.nameStart + offset])
        outputBuffer.add(' ')
        appendBigInt(values[varId].num)
        outputBuffer.add(' ')
        appendBigInt(values[varId].den)
        outputBuffer.add('\n')
        maybeFlush()
    if branch >= 4:
      dfsStack.setLen(frameIdx)
    else:
      dfsStack[frameIdx].nextBranch = branch + 1
      let childIdx = trieNodes[nodeIdx].children[branch]
      if childIdx >= 0:
        dfsStack.add((childIdx, 0))
```

`emitTrieSorted` visits each node before its `a`, `c`, `g`, and `t` children.
An explicit `dfsStack` prevents stack overflow on long variable names.

## Complexity

Let `C` be the input byte length and `V` the total variable-name length per case.
Let `L` be the limb count (`ceil(digits / 9)`) of the active fractions.

This table reports time and space costs per phase.

| Phase | Time | Space |
| --- | --- | --- |
| Read and parse input | `O(C)` | `O(C)` |
| Trie insert, lookup, and sorted output | `O(V)` | `O(V)` |
| Big-integer multiply (Karatsuba) | `O(L^1.585)` | `O(L)` |
| Big-integer divide and Lehmer GCD | `O(L^2)` | `O(L)` |
| Buffered decimal output | `O(L)` per value | `O(1)` block (`256 KiB`) |

Naive schoolbook arithmetic with unreduced fractions can double digit counts rapidly and waste `O(L^2)` work on every multiplication.
Cross-cancellation, Karatsuba multiplication, and Lehmer GCD keep both fraction sizes and per-operation costs small.
