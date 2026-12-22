# MAR - Markov Algorithm (SPOJ)

https://www.spoj.com/problems/MAR/

## Problem

You design six Markov replacement rule sets, one per task.
Each rule has the form `abc->def` and replaces the leftmost match of `abc` with `def`.
After each replacement, the scan restarts from the first rule and stops when no rule applies.

There is no input data.
You output the rule count and rules for each task in order.
Each solved task awards `1 + 1/N` points, where `N` is its rule count.

| Task | Transform | Rules | Score |
| --- | --- | --- | --- |
| 1 | Balanced brackets `()` -> `RIGHT` or `WRONG` | 10 | 1.1000 |
| 2 | `A+B=?` -> `A+B=sum` (up to 100 digits) | 112 | 1.0089 |
| 3 | Reverse uppercase string ending in `?` | 71 | 1.0141 |
| 4 | Binary integer -> `z` repeated that many times | 4 | 1.2500 |
| 5 | Sort uppercase string ending in `?` | 326 | 1.0031 |
| 6 | `A_B=?` -> `gcd(A, B)` in decimal | 229 | 1.0044 |

| Item | Value |
| --- | --- |
| Input | None |
| Max intermediate string growth | 100000 symbols |
| Time limit | 1000 ms |
| Source limit | 50000 bytes |
| Memory limit | 1536 MB |
| Total score | 6.3804 |

## Idea

The program emits deterministic Markov rule sets for all six tasks using buffered output.
Every rule has a non-empty left-hand side, printable ASCII characters, and no `-` or `>` inside operands.

- Task 1 collapses matched pairs to `a` and merges any unmatched bracket with `w`.
- Task 2 adds column by column from right to left using unary tokens and a carry flag.
- Task 3 encodes `A` through `Z` into 3-trit base-3, reverses the trits, and decodes them with a cursor.
- Task 4 doubles `z` tokens across remaining binary digits and deletes `0` at the end.
- Task 5 swaps every inverted adjacent uppercase pair and deletes `?`.
- Task 6 converts both integers to binary, runs Stein's binary GCD, and converts the result back to decimal.

## Why It Works

1. Task 1 preserves bracket balance when reducing `()`, `(a)`, and `aa` to `a`.
   Any leftover bracket becomes `w`, absorbs all `a` and `w` symbols, and turns into `WRONG`.
   Only a single `a` remains for balanced input, producing `RIGHT`.

2. Task 2 marks consumed operand digits as `a..j` and restores them at the end.
   Each column emits flag `q` and `d` copies of `u` into `@`, where `u` becomes `U` and never crosses output digits.
   Ten `U` tokens form carry `k`, `Q` emits the next digit, and `r` restores `a..j` to `0..9`.

3. Task 3 avoids `26 * 26` swap rules by encoding letters into three ternary symbols (`0`, `1`, `2`).
   A carry cursor `a`, `b`, or `c` moves each rightmost trit past already reversed `x`, `y`, and `z` symbols.
   Decoding uses cursor `d` with reversed 3-trit patterns so adjacent blocks never misalign.

4. Task 4 gives each `1` and `z` weight `2^r`, where `r` counts binary digits to its right.
   Rules `z0->0zz`, `z1->1zz`, and `1->z` preserve total weight while moving `z` tokens right.
   Rule `0->` fires last, leaving the exact count of `z` symbols.

5. Task 5 applies adjacent bubble-sort swaps `yx->xy` for every pair with `y > x` and erases `?`.
   Each swap strictly decreases the inversion count, so the string ends sorted with zero length growth.

6. Task 6 uses binary so large inputs stay far under the 100000-symbol growth limit.
   Module 1 builds MSB-first binary (`u=0`, `v=1`), and Module 2 runs Stein's GCD with `K` tracking shared powers of 2.
   When `A == B`, `B` is erased, each `K` becomes a trailing `u`, and Module 3 doubles a decimal accumulator left to right.

## Code

Task 1 (balanced brackets) and Task 4 (binary to unary):

```nim
proc buildBracketRules() =
  addRule("()", "a")
  addRule("(a)", "a")
  addRule("aa", "a")
  addRule("aw", "w")
  addRule("wa", "w")
  addRule("ww", "w")
  addRule("(", "w")
  addRule(")", "w")
  addRule("w", "WRONG")
  addRule("a", "RIGHT")
```

```nim
proc buildBinaryToUnaryRules() =
  addRule("z0", "0zz")
  addRule("z1", "1zz")
  addRule("1", "z")
  addRule("0", "")
```

Task 3 (ternary reverse with aligned cursor decoding):

```nim
proc buildReverseRules() =
  for letterIdx in 0..25:
    let letter = char(ord('A') + letterIdx)
    let d0 = letterIdx mod 3
    let d1 = (letterIdx div 3) mod 3
    let d2 = (letterIdx div 9) mod 3
    addRule($letter & "e", "e" & $TernaryInput[d2] & $TernaryInput[d1] & $TernaryInput[d0])
  addRule("?", "e|")
  addRule("e", "")
  for carryCh in TernaryCarry:
    for outCh in TernaryOutput:
      addRule($carryCh & $outCh, $outCh & $carryCh)
  for idx in 0..2:
    addRule($TernaryCarry[idx], $TernaryOutput[idx])
  for idx in 0..2:
    addRule($TernaryInput[idx] & "|", "|" & $TernaryCarry[idx])
  addRule("|", "d")
  for letterIdx in 0..25:
    let letter = char(ord('A') + letterIdx)
    let d0 = letterIdx mod 3
    let d1 = (letterIdx div 3) mod 3
    let d2 = (letterIdx div 9) mod 3
    addRule("d" & $TernaryOutput[d0] & $TernaryOutput[d1] & $TernaryOutput[d2],
            $letter & "d")
  addRule("d", "")
```

Task 5 (bubble-sort rule generator) and buffered emitter:

```nim
proc buildSortRules() =
  for highIdx in 1..25:
    let highChar = char(ord('A') + highIdx)
    for lowIdx in 0 ..< highIdx:
      let lowChar = char(ord('A') + lowIdx)
      addRule($highChar & $lowChar, $lowChar & $highChar)
  addRule("?", "")
```

```nim
proc solve() =
  taskRules = newSeqOfCap[string](350)
  buildBracketRules()
  emitTaskRules()
  buildAdditionRules()
  emitTaskRules()
  buildReverseRules()
  emitTaskRules()
  buildBinaryToUnaryRules()
  emitTaskRules()
  buildSortRules()
  emitTaskRules()
  buildGcdRules()
  emitTaskRules()
  flushOutput()
```

## Complexity

The Nim generator emits all 752 rules in `O(1)` time and `O(1)` extra space.
Output size is constant (under 6 KB), buffered through `FlushBlockBytes = 1 shl 18`.

Under Markov execution on an input of length `L` (or numeric value `V`):

- Task 1 uses at most `O(L)` rule applications and grows by at most 4 symbols.
- Task 2 uses `O(L^2)` rule applications for `L`-digit addition and grows by about `L + 20` symbols.
- Task 3 uses `O(L^2)` rule applications and reaches length `3L + 1`.
- Task 4 uses `O(V)` rule applications and peaks at `V + L` symbols.
- Task 5 uses `O(L^2)` swaps and never increases string length.
- Task 6 uses `O(log^3 V)` rule applications and `O(log V)` symbols.
