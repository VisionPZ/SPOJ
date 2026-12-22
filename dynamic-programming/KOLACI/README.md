# KOLACI — Cookies (SPOJ)

<https://www.spoj.com/problems/KOLACI/>

## Problem

Cookies of different types sit in a circle. Mara names a cookie still on the table; the twins find it and eat its two neighbors. They fight when those two neighbors are of different types. Count the naming sequences that never make them fight, modulo 10007.

The input is one integer N and a string of N lowercase letters giving the cookie types around the circle. The output is one integer: the number of quarrel-free games.

| Item | Bound |
|---|---|
| Cookies N | 3 to 75 |
| Cookie types | lowercase `a` to `z` |
| Judge limit | 1.217 s, 1536 MB, 50000 B source |

Sample input one:

```
8
cibaboca
```

Sample output one:

```
4
```

Sample input two:

```
5
aabab
```

Sample output two:

```
5
```

Sample input three:

```
11
fffffffffff
```

Sample output three:

```
388
```

## Idea

Every move is a pivot cookie swallowing one neighbor on its left and one on its right, like a zip closing from both sides. A whole game is a nest of such swallows, so a circle can be solved by interval dynamic programming instead of by listing games.

The algorithm keeps, for every circular arc and every possible survivor, the number of ways to shrink that arc to the survivor. The last move of an arc picks a pivot, eats a left block and a right block, and those two block roots must share a type. The middle arc shrinks to the pivot, and the moves of the three parts can be shuffled freely.

Each state tries `O(length^2)` splits, and there are `O(N^3)` states, so the total is `O(N^5)`. Listing every game instead is exponential: even N = 20 already has billions of them.

The takeaway: pair-eating around a pivot is a nested structure, and nested structures are interval DP.

## Why It Works

1. An eaten pair and everything removed inside it forms a nested, non-crossing family: two pairs cannot cross, because each would need the other removed first.
2. In any arc that shrinks to one survivor, look at the final move. Its pivot is the survivor. One eaten cookie lies in a left block and the other in a right block. The middle block has already shrunk to the survivor.
3. The two eaten cookies are neighbors of the pivot at that moment, so their types must be equal. That is exactly the no-fight condition.
4. Before the final move the three blocks evolve independently. Interleaving their moves gives `(A+B+C)! / (A! B! C!)` orders, where A, B, C are the move counts of the middle, left and right blocks.
5. For odd N one cookie survives. Summing the arc counts over every survivor and every starting point counts each game once.
6. For even N two cookies survive. Cutting the circle between them gives two arcs that shrink to one cookie each, and the cuts are summed the same way.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `reduceWays` | ways to shrink an arc down to one chosen survivor |
| `colorWays` | ways to shrink an arc to one cookie of a given color |
| `matchWays` | products of equal-colored roots for two arcs |
| `mixWays` | multinomial shuffle of three independent move lists |

The table names the four memoized quantities.

A script trace of the first sample lists every valid game. The numbers are 1-based cookie labels:

```
cibaboca: 4 games
  (4, 8, 2)
  (4, 8, 6)
  (8, 4, 2)
  (8, 4, 6)
```

Four sequences match the statement's clarification, so the sample answer is 4.

## Code

**Input scan.** One buffer holds all bytes, and the parser walks it once.

```nim
  var scanPos = 0
  while scanPos < content.len and content[scanPos] notin {'0'..'9'}:
    inc scanPos
  var numberValue = 0
  while scanPos < content.len and content[scanPos] in {'0'..'9'}:
    numberValue = numberValue * 10 + (int(content[scanPos]) - firstDigitValue)
    inc scanPos
```

Skipping non-digits accepts spaces, tabs, CRLF and blank lines around N. The letter loop then keeps only `a` to `z`.

**Circle helpers.** Arcs wrap around, so indexes move modulo N.

```nim
proc circularNext(index: int): int =
  if index + 1 < cookieCount: index + 1 else: 0

proc circularPrevious(index: int): int =
  if index - 1 >= 0: index - 1 else: cookieCount - 1

proc arcLength(start, finish: int): int =
  if finish >= start: finish - start + 1
  else: finish + cookieCount - start + 1
```

`arcLength` is the number of cookies on the arc, wrapped when needed. Each helper is O(1).

**Shuffle count.** The multinomial is two binomials.

```nim
proc mixWays(a, b, c: int): int =
  (binomialTable[a + b + c][a + b] * binomialTable[a + b][a]) mod answerModulo
```

It counts the orders of three independent move lists of sizes a, b and c. The binomial table is built once for N up to 75.

**Final-move split.** This is the heart of `reduceWays`.

```nim
          let middleOps = (totalSize - leftSize - rightSize) div 2
          var ways = mixWays(middleOps, leftSize div 2, rightSize div 2)
          ways = (ways * reduceWays(circularNext(leftEnd), mid, circularPrevious(rightStart))) mod answerModulo
          ways = (ways * matchWays(lo, leftEnd, rightStart, hi)) mod answerModulo
          total = (total + ways) mod answerModulo
```

Both side blocks must have odd sizes, which the two parity guards enforce. The middle call shrinks the remaining arc to `mid`, and the result is memoized.

**Equal-type pairing.** `matchWays` sums over the 26 types.

```nim
proc matchWays(a, b, c, d: int): int =
  let memoPos = matchMemoIndex(a, b, c, d)
  if matchMemo[memoPos] >= 0:
    return int(matchMemo[memoPos])
  var total = 0
  for color in 0 ..< cookieTypeCount:
    total = (total + colorWays(a, b, color) * colorWays(c, d, color)) mod answerModulo
```

A left root and a right root of the same type contribute their product. The memo turns repeated pairs into one lookup.

**Odd N.** Every start point and survivor is summed.

```nim
    for start in 0 ..< cookieCount:
      for mid in 0 ..< cookieCount:
        total = (total + reduceWays(start, mid, circularPrevious(start))) mod answerModulo
```

`circularPrevious(start)` is the last cookie before the start, so the arc is the whole circle.

**Even N.** The circle is cut into two arcs at the two surviving cookies, and both arc counts multiply.

```nim
              var ways = (reduceWays(leftCut, leftRoot, leftFinish) * reduceWays(rightCut, rightRoot, rightFinish)) mod answerModulo
              ways = (ways * mixWays(0, arcLength(leftCut, leftFinish) div 2, arcLength(rightCut, rightFinish) div 2)) mod answerModulo
              total = (total + ways) mod answerModulo
```

The `mixWays` with a zero first argument shuffles the two arcs' moves. Each cut is a different starting point, so the sum covers every game.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read | `O(N)` | `O(N)` |
| Binomial table | `O(N^2)` | `O(N^2)` |
| Arc DP | `O(N^5)` | `O(N^3)` |
| Match memo | `O(N^4 * 26)` | `O(N^4)` |
| Output | `O(1)` | `O(1)` |

The table shows the DP dominates.

| Measure | Big O |
|---|---|
| Time | `O(N^5)` |
| Space | `O(N^4)` |

With N at most 75 the worst run is about 170 ms locally, far under the 1.217 s judge limit. The naive alternative, listing every game, is exponential in N and dies long before 20 cookies.
