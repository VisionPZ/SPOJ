# PBOARD — Blocks for kids (SPOJ)

<https://www.spoj.com/problems/PBOARD/>

## Problem

Count the ways to split a 2 by N strip into two smaller strips, tile each half with four fixed pieces, and hand one half to each son. The four pieces are a 2 by 2 square, an L of three cells, a vertical domino and a single cell, and none may be rotated.

A size n board is a 2 by n rectangle. A tiling covers every cell exactly once. Kango gets a size k board and Dango a size N-k board for some k from 0 to N. Two gifts differ when either tiled board differs.

Input is a sequence of boards, one integer N per line, ended by -1. Output is one line per board: the number of gift pairs modulo 10007.

| Item | Bound |
|---|---|
| Board size N | 0 to 1,000,000,000 |
| Cases per file | at most 10,000 |
| Terminator | -1, not processed |
| Modulus | 10007 |
| Judge limit | 1 s, 1536 MB, 50000 B source |

The sample input:

```
0
1
2
-1
```

The sample output:

```
1
4
16
```

## Idea

Count the tilings of one board, then pair them up. The number of tilings of a single 2 by n board is a small sequence, and the gift count is that sequence convolved with itself: for each split k, multiply Kango's tilings by Dango's.

Think of two stacks of cards: the number of ways to deal the whole deck into two hands of sizes k and N-k is the sum of products, which is a convolution.

The tiling count obeys `f(n) = 2*f(n-1) + 2*f(n-2)` with `f(0) = 1` and `f(1) = 2`. Its convolution `g` obeys a four-term recurrence, `g(n) = 4*g(n-1) - 8*g(n-3) - 4*g(n-4)`. A 4 by 4 companion matrix raised to the N-th power answers one query in `O(log N)` steps.

Walking the recurrence one step at a time costs `O(N)` per query, which is a billion steps for the largest board. Matrix exponentiation needs about 30 small matrix products instead.

The takeaway: a convolution of a recurrence is again a recurrence, and matrix powers make it fast.

## Why It Works

1. A tiling of the 2 by n board is built left to right. In one column, a domino or two single cells finish locally, a 2 by 2 square fills two columns, and the L fills the column plus the bottom cell of the next one.
2. Tracking those carried cells gives the closed form `f(n) = 2*f(n-1) + 2*f(n-2)`, checked against the statement: `f(0)=1`, `f(1)=2`, `f(2)=6`.
3. The two gifts are independent tilings, so the total is `g(N) = sum over k of f(k)*f(N-k)`, the convolution of `f` with itself.
4. Convolution multiplies generating functions. Since `F(x) = 1/(1-2x-2x^2)`, we get `G(x) = F(x)^2 = 1/(1-2x-2x^2)^2`.
5. Squaring the denominator gives `1 - 4x + 8x^3 + 4x^4`, so the coefficients obey `g(n) = 4*g(n-1) - 8*g(n-3) - 4*g(n-4)`.
6. The companion matrix of that recurrence, raised to `N-3` by repeated squaring, produces `g(N)` in `O(log N)`.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `f(n)` | tilings of one 2 by n board |
| `g(n)` | gift pairs for board N=n, the convolution |
| `f(n) = 2f(n-1)+2f(n-2)` | one-board recurrence |
| `g(n) = 4g(n-1)-8g(n-3)-4g(n-4)` | gift-pair recurrence |

The table names each quantity the code computes.

A script trace for the first boards:

```
f: [1, 2, 6, 16, 44]
g: [1, 4, 16, 56, 188]
N=2: 1*6 + 2*2 + 6*1 = 16
N=3: 1*16 + 2*6 + 6*2 + 16*1 = 56
N=4: 1*44 + 2*16 + 6*6 + 16*2 + 44*1 = 188
```

Each line pairs Kango's board with Dango's board and sums the products.

## Code

**Integer scanner.** One buffer holds all of stdin, and a cursor walks it.

```nim
proc nextInt(): int =
  while scanPos < inputData.len and inputData[scanPos] notin {'0'..'9', '-'}:
    inc scanPos
  var sign = 1
  if scanPos < inputData.len and inputData[scanPos] == '-':
    sign = -1
    inc scanPos
  if scanPos >= inputData.len or inputData[scanPos] notin {'0'..'9'}:
    return -1
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    value = value * 10 + (int(inputData[scanPos]) - 48)
    inc scanPos
  sign * value
```

Whitespace, tabs and CRLF are skipped, and a missing digit reports -1, which also terminates the end of input.

**Matrix product.** The 4 by 4 product stays modulo 10007.

```nim
proc multiply(left, right: Matrix): Matrix =
  for row in 0..<matrixSize:
    for column in 0..<matrixSize:
      var total = 0
      for k in 0..<matrixSize:
        total = (total + left[row][k] * right[k][column]) mod modulus
      result[row][column] = total
```

Negative coefficients are stored as `modulus - 8` and `modulus - 4`, so every factor is non-negative.

**Power table.** The first 31 powers of the companion matrix are built once.

```nim
var powers: array[31, Matrix]
powers[0][0][0] = 4
powers[0][0][2] = modulus - 8
powers[0][0][3] = modulus - 4
powers[0][1][0] = 1
powers[0][2][1] = 1
powers[0][3][2] = 1
for level in 1..30:
  powers[level] = multiply(powers[level - 1], powers[level - 1])
```

Row 0 applies the recurrence, and rows 1 to 3 shift the previous answers down.

**One query.** The base vector holds `g(3)` down to `g(0)`.

```nim
proc boardAnswer(boardSize: int): int =
  if boardSize < matrixSize:
    return baseAnswers[boardSize]
  var vector = [baseAnswers[3], baseAnswers[2], baseAnswers[1], baseAnswers[0]]
  var exponent = boardSize - 3
  var level = 0
  while exponent > 0:
    if (exponent and 1) == 1:
      vector = applyMatrix(powers[level], vector)
    exponent = exponent shr 1
    inc level
  vector[0]
```

Each set bit of the exponent applies one precomputed matrix to the vector.

**Buffered output.** Answers collect in one string flushed in blocks.

```nim
var outputBuffer = ""
proc emit(value: int) =
  outputBuffer.add $value
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

The block cap keeps memory flat no matter how many cases arrive.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read all input | `O(input bytes)` | `O(input bytes)` |
| Build 31 matrix powers | `O(30 * 4^3)` | `O(30 * 4^2)` |
| Answer one board | `O(log N * 4^2)` | `O(1)` |
| Write output | `O(output bytes)` | `O(flush block)` |

| Measure | Big O |
|---|---|
| Time | `O(input + cases * log N)` |
| Space | `O(input bytes)` |

The table shows every board costs about 30 tiny matrix-vector products. Stepping the recurrence by hand would cost `O(N)` per board, up to a billion iterations.
