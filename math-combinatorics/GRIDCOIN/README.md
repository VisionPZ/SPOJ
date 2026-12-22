# GRIDCOIN — Placing Coins on a Grid (SPOJ)

<https://www.spoj.com/problems/GRIDCOIN/>

## Problem

Put R identical coins on an N × M grid, at most one coin per cell, so that every row and every column holds at least one coin. Count the placements and print the count modulo 1000000007.

Input: the first line holds the number of test cases T. Each of the next T lines holds three integers N, M and R. Output: T lines, one count per test case.

The bounds from the statement:

| Item | Bound |
|---|---|
| Test cases T | 1 to 100 |
| Grid sides N, M | 1 to 200 |
| Coins R | 1 to N × M |
| Judge limit | 1 s, 1536 MB, 50000 B source |

The largest grid has 40000 cells, so factorials up to 40000 cover every case.

The sample input:

```
3
1 1 1
2 1 1
2 3 3
```

The sample output:

```
1
0
6
```

## Idea

Count the opposite of what you want: crossings-out, not placements. Declare i rows and j columns empty, then place the coins in the remaining (N-i)(M-j) cells. Inclusion-exclusion over those declarations keeps only placements with no empty row or column.

Think of counting valid tickets by subtracting the ones with a missing stamp, then adding back the ones missing two stamps.

After one factorial table of size maxCells, each test case costs at most N × M steps. Listing every R-cell subset instead costs C(N × M, R) steps, which is hopeless on a 200 × 200 grid.

Takeaway: empty rows and columns are easier to force than filled ones.

## Why It Works

1. With i chosen rows and j chosen columns forced empty, any R of the remaining (N-i)(M-j) cells are allowed, giving C((N-i)(M-j), R) placements.
2. A placement with e empty rows is counted C(e, i) times at level i. The signed sum over i is (1-1)^e, which is 0 unless e = 0.
3. The same argument for columns multiplies the filter by another (1-1)^f, so only fully covered placements survive.
4. Signs alternate with i+j because every extra forced-empty line adds one subtraction.

The main terms:

| Term | Meaning |
|---|---|
| `emptyRows`, `emptyColumns` | rows and columns declared empty |
| `keptRows`, `keptColumns` | rows and columns still usable |
| `cellCount` | `keptRows * keptColumns`, the usable cells |
| `combination(cellCount, coins)` | ways to place the coins there |
| `(emptyRows + emptyColumns) and 1` | parity that picks the sign |

The table names each quantity in the sum.

A script trace for the sample case N=2, M=3, R=3:

```
i=0 j=0  C(2,0)*C(3,0)*C(6,3) = 1*1*20 = 20   +
i=0 j=1  C(2,0)*C(3,1)*C(4,3) = 1*3*4 = 12   -
i=1 j=0  C(2,1)*C(3,0)*C(3,3) = 2*1*1 = 2   -
total = 20 - 12 - 2 = 6
```

The total 6 is the sample answer. Terms with fewer than R usable cells never enter the sum.

## Code

**Input scan.** One pass over the whole input, with no token allocation.

```nim
proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    inc pos
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - firstDigitValue
    inc pos
  value
```

The scanner skips any separator, so spaces, tabs, CRLF and blank lines all parse. It costs one pass over the input bytes.

**Modular inverse.** Fermat's little theorem turns the last factorial into its inverse.

```nim
inverseFactorial[maxCells] = powerMod(factorialTable[maxCells], modulusValue - 2)
var value = maxCells
while value > 0:
  inverseFactorial[value - 1] = inverseFactorial[value] * int64(value) mod modulusValue
  dec value
```

The exponent is modulusValue - 2. Each step is one multiply and one mod.

**Binomial coefficient.** Table lookups replace a per-call product.

```nim
proc combination(total: int, chosen: int): int64 =
  if chosen < 0 or chosen > total:
    return 0
  var product = factorialTable[total] * inverseFactorial[chosen] mod modulusValue
  product = product * inverseFactorial[total - chosen] mod modulusValue
  product
```

Out-of-range picks return 0, which keeps impossible terms harmless. Every product stays below 1e18, so int64 never overflows.

**Inclusion-exclusion.** The outer loop walks the forced-empty rows.

```nim
    for emptyRows in 0..rows:
      let keptRows = rows - emptyRows
      if keptRows * columns < coins:
        break
```

The break fires as soon as the usable cells drop below the coin count.

Each term multiplies three binomials and folds in its sign.

```nim
        var term = rowChoice * combination(columns, emptyColumns) mod modulusValue
        term = term * combination(cellCount, coins) mod modulusValue
        if ((emptyRows + emptyColumns) and 1) == 1:
          answer -= term
          if answer < 0:
            answer += modulusValue
        else:
          answer += term
          if answer >= modulusValue:
            answer -= modulusValue
```

The answer stays in [0, modulusValue) after each step, so no negative residue escapes.

**Output.** One growable buffer, flushed in blocks.

```nim
  outputBuffer.add $answer
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
stdout.write outputBuffer
```

## Complexity

Every phase in one table:

| Phase | Time | Space |
|---|---|---|
| Read | one pass over input bytes | input bytes |
| Factorials | O(maxCells) | O(maxCells) |
| Per case | O(N × M) worst | O(1) |
| Output | O(T) | block buffer |

The table shows the table build is the only memory cost.

The overall bounds:

| Measure | Big O |
|---|---|
| Time | O(maxCells + sum of N × M over cases) |
| Space | O(maxCells) |

Enumerating R-cell subsets would cost O(C(N × M, R) × R) instead, so inclusion-exclusion is the whole point.
