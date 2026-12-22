# ELEC — Electrical Engineering (SPOJ)

<https://www.spoj.com/problems/ELEC/>

## Problem

A network of nodes is joined by connections, and every connection carries a complex impedance: a number with a real part and an imaginary part. For each asked pair of nodes, print the equivalent impedance between them, or `no connection` when no path joins them.

Input holds several test cases. Each starts with `N C Z`: the number of nodes, connections and queries. Then `C` connection lines `u v re im` follow, then `Z` query lines `u v`. A line `0 0 0` ends the input and is not evaluated. Blank lines separate the cases and can be ignored.

Output prints one line per query, `re im` with two decimals, and a blank line after each test case.

| Item | Bound |
|---|---|
| Nodes N | 1 to 100 |
| Connections C | 0 to 1000 |
| Queries Z | 0 to 10 |
| Impedance parts | 10^-3 < abs(d) < 10^3 |
| Judge limit | 3 s, 1536 MB, 50000 B source |

The small node bound (N at most 100) is what makes a direct linear solve affordable.

The sample input:

```
5 10 3
3 1 12.317 -0.779
5 3 30.107 0.289
5 1 27.447 -22.649
4 2 15.351 24.371
5 5 19.63 -3.549
2 2 11.841 18.757
4 5 4.834 -16.542
3 5 5.022 -22.387
2 5 24.768 -22.356
5 2 27.351 12.053
1 2
2 3
3 3

10 10 4
9 8 6.36 17.411
1 3 27.596 -6.484
9 10 4.735 -8.282
8 8 6.901 27.939
8 4 14.894 3.729
5 4 14.311 -2.422
10 10 11.009 6.225
4 4 3.196 -32.703
10 9 15.282 -14.799
3 9 20.473 27.158
10 9
8 1
2 9
9 6
```

The sample output:

```
23.37 -7.26
19.61 -6.97
0.00 0.00

3.79 -5.46
54.43 38.09
no connection
no connection
```

## Idea

A network of impedances behaves exactly like a resistor network, so we can measure it instead of simplifying it. Imagine hooking a pump between the two nodes: push one unit of current in, and the pressure difference you measure is the equivalent impedance.

The program builds the network's Laplacian matrix from admittances (1 / impedance), grounds the sink node, and solves one small complex linear system per query with Gaussian elimination. Each query costs `O(N^3)`, at most a million operations for N = 100.

Merging lines one at a time with the six transformations is the slower road. A bridge has no series or parallel pair, so a greedy reducer gets stuck even though an answer exists.

The takeaway: one linear solve replaces any clever reduction order.

## Why It Works

1. Kirchhoff's current law at a node says the currents leaving it sum to the current injected there. With admittance y = 1/z, the current on edge (u,v) is (V_u - V_v) y.
2. Collecting those terms gives L V = I. The matrix L has the sum of incident admittances on its diagonal and -y off the diagonal for every edge.
3. The sink is fixed at voltage 0, so its row and column leave the system. The reduced matrix is invertible once only the source's connected component is kept.
4. Injecting one amp at the source makes V_source equal the equivalent impedance, because V = I Z and V_sink is 0.
5. Parallel edges simply add admittances. A self-loop adds and subtracts the same value, so it changes nothing.
6. Two nodes with no path never share a component, and the union-find check reports that as no connection.

| Term | Meaning |
|---|---|
| `admitRe`, `admitIm` | admittance 1/z, how easily current flows |
| `matrixRe`, `matrixIm` | grounded Laplacian, the network as a matrix |
| `rhsRe`, `rhsIm` | one unit of injected current |
| `solutionRe`, `solutionIm` | node voltages, equal to the equivalent impedance at the source |

The table names each quantity inside the system.

A script trace for a triangle with edges 1-2 at 1+1i, 2-3 at 2+0.5i, 1-3 at 0.5+2i, query 1-3:

```
Admittances:
  edge 1-2: z = 1+1j  ->  y = 0.500000-0.500000j
  edge 2-3: z = 2+0.5j  ->  y = 0.470588-0.117647j
  edge 1-3: z = 0.5+2j  ->  y = 0.117647-0.470588j
Grounded Laplacian (sink 3 removed), rows/cols 1,2:
  [0.6176-0.9706j  -0.5000+0.5000j]
  [-0.5000+0.5000j  0.9706-0.6176j]
Right-hand side: [1+0j, 0+0j]
Solution V1 = 0.750000+1.178571j  (this is the equivalent impedance)
```

The trace ends at 0.75 + 1.18j, which the program prints as `0.75 1.18`.

## Code

**Input scanner.** Whole stdin is read once and the parser walks the buffer by index.

```nim
proc skipSeparators() =
  while scanPos < inputData.len and inputData[scanPos] in {' ', '\t', '\n', '\r'}:
    inc scanPos
```

Blank lines, tabs and CRLF all count as separators, so the case layout never matters and no line-based reader is needed.

**Real parser.** Impedances arrive as decimal text, so they are parsed digit by digit.

```nim
  if scanPos < inputData.len and inputData[scanPos] == '.':
    inc scanPos
    var scale = 0.1
    while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
      value += float64(int(inputData[scanPos]) - digitOffset) * scale
      scale *= 0.1
      inc scanPos
      sawDigit = true
```

Fraction digits add with a shrinking scale, so one pass handles `12.317` and `-0.779` alike.

**Connectivity.** Union-find decides whether a query is answerable before any solve.

```nim
proc findRoot(node: int): int =
  var current = node
  while parent[current] != current:
    parent[current] = parent[parent[current]]
    current = parent[current]
  current
```

Path halving keeps each check near constant time, so a query between different components costs almost nothing.

**Grounded Laplacian.** Only the source's component is numbered, and the sink is left out.

```nim
  let sourceRoot = findRoot(source)
  var size = 0
  for node in 1..nodeCount:
    if node != ground and findRoot(node) == sourceRoot:
      nodePosition[node] = size
      inc size
```

Dropping other components keeps the reduced matrix invertible even when the graph has isolated nodes.

**Matrix assembly.** Each edge adds its admittance to two diagonals and subtracts it from two off-diagonal entries.

```nim
    let impedanceNorm = impedanceRe * impedanceRe + impedanceIm * impedanceIm
    let admitRe = impedanceRe / impedanceNorm
    let admitIm = -impedanceIm / impedanceNorm
```

Dividing by the squared magnitude turns 1/z into (re - i im) / (re^2 + im^2), with no complex library.

**Elimination.** Partial pivoting picks the largest entry in the column, then eliminates below it.

```nim
      let factorRe = (entryRe * pivotRe + entryIm * pivotIm) / pivotNorm
      let factorIm = (entryIm * pivotRe - entryRe * pivotIm) / pivotNorm
```

The multiplier is the complex ratio entry / pivot; runtime checks are off because every index is bounded by the component size.

**Output.** Two decimals are written by hand into one buffer.

```nim
  var scaled = value * 100.0
  var rounded: int64
  if scaled >= 0.0:
    rounded = int64(scaled + 0.5)
  else:
    rounded = -int64(-scaled + 0.5)
```

Scaling by 100 and rounding away from zero yields the two decimal digits, and the buffer flushes in blocks.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read | `O(input bytes)` | `O(input bytes)` |
| Per query: build | `O(N^2 + C)` | `O(N^2)` |
| Per query: eliminate | `O(N^3)` | `O(N^2)` |
| Output | `O(output bytes)` | `O(1)` |

With N at most 100, even ten queries per case stay far inside the limit.

| Measure | Big O |
|---|---|
| Time | `O(input + sum over queries of N^3)` |
| Space | `O(input + N^2)` |

A reduction-based solution has no fixed bound, because a bridge blocks series and parallel steps, while the linear solve always finishes in `O(N^3)`.
