# ENVIRON — Environmental Engineering (SPOJ)

<https://www.spoj.com/problems/ENVIRON/>

## Problem

`N` points sit one unit apart on a circle, each marked `1` (water surplus) or `0` (water shortage), with equal counts of both. Connect every `1` to exactly one `0` by a pipe that rises to an integer duct height, runs along the circle, and drops back to the ground. Pipes must not cross, and the total pipe length must be as small as possible.

Input is several test cases separated by blank lines. Each case starts with `N` and then `N` bits. A case with `N = 0` ends the input and is not evaluated. For each case, print the minimum total length with two decimals.

| Item | Bound |
|---|---|
| Locations per case | `0 <= N <= 500`, even, equal `0` and `1` counts |
| Test cases | unbounded, separated by blank lines |
| Adjacent spacing | 1 unit along the circle |
| Judge limit | 5.726 s, 1536 MB, 50000 B source |

The circle holds `N` unit gaps, so its radius is `R = N/(2*pi)`. That radius, not `N` alone, decides how much extra length a lifted arc costs.

Sample input:

```
4
1 0 0 1

8
1 1 1 1 0 0 0 0

0
```

Sample output:

```
9.14
31.00
```

## Idea

Think of nesting measuring cups: a wide pipe must ride above every pipe tucked inside it, while pipes side by side can share one height. So the only thing that costs extra is how deeply pipes nest.

At one height the pipes are disjoint arcs, since two arcs on the same circle would share space. A pipe that encloses another one must sit one level higher, because its run passes over the inner pipe's vertical riser. Together these facts force the height of a pipe to be `1 + (tallest pipe inside it)`.

The algorithm is an interval DP on the circle. For each interval it keeps the cheapest cost and the height that cost needs. It pairs the left end with a partner, adds the pipe cost, and joins the inside interval with the remaining interval. Each interval is solved once, giving `O(N^3)` work.

A pipe of span `d` at height `h` costs `d + 2h + d*h/R`. The first term is the ground arc, `2h` is the pair of risers, and `d*h/R` is the extra arc length from lifting the run to height `h`.

The naive alternative tries every matching and every height assignment. That count is exponential, while the DP shares one best answer per interval.

## Why It Works

1. No crossing means the arcs are laminar: any two are disjoint or one contains the other.
2. Two pipes at the same height must be disjoint, because their arcs would lie on the same circle.
3. A pipe whose arc passes over another pipe's endpoint must be higher, because the inner riser reaches its own height.
4. Facts 2 and 3 force each pipe to height `1 + (tallest pipe inside it)`.
5. Raising a pipe only adds cost, so the cheapest matching also fixes the smallest height. One `(cost, height)` pair per interval is enough.
6. There is always an unused gap between outermost pipes. Cutting there turns the circle into a line without cutting any pipe.
7. Running the line DP on the doubled array and taking the best window of `N` positions covers every possible cut.

| Term | Meaning |
|---|---|
| `d` | ground span of a pipe, in unit gaps |
| `h` | duct height of a pipe |
| `R` | circle radius, `N/(2*pi)` |
| `d + 2h` | ground arc plus the two vertical risers |
| `d*h/R` | extra arc length from lifting the run to height `h` |
| `w = 2 + d/R` | cost added by one extra unit of height |

A script traced the two sample cases through the pipe formulas:

```
sequence 1001 N 4 R = N/2pi = 0.63662
  pipe 0-1  d=1  h=1  cost=1+2*1+1*1/R = 4.570796
  pipe 3-2  d=1  h=1  cost=1+2*1+1*1/R = 4.570796
  total = 9.141593  ->  9.14
sequence 11110000 N 8 R = N/2pi = 1.27324
  pipe 0-7  d=1  h=1  cost=1+2*1+1*1/R = 3.785398
  pipe 1-6  d=3  h=2  cost=3+2*2+3*2/R = 11.712389
  pipe 2-5  d=3  h=2  cost=3+2*2+3*2/R = 11.712389
  pipe 3-4  d=1  h=1  cost=1+2*1+1*1/R = 3.785398
  total = 30.995574  ->  31.00
```

In the second case two short pipes sit at height 1, and the two wider pipes above them pay height 2.

## Code

**Bulk input.** One buffer holds the whole stream, so parsing never touches the stream twice.

```nim
var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add ' '
```

**Integer scanner.** It walks the buffer once and skips any non-digit, so blank lines, tabs and CRLF all parse the same.

```nim
proc nextInt(): int =
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + int(inputData[scanPos]) - firstDigitValue
    inc scanPos
  value
```

**Interval DP.** Lengths grow by two, and a window of length `N` on the doubled array is one cut of the circle.

```nim
  for length in countup(2, locationCount, 2):
    for left in 0..(doubledCount - length):
      let right = left + length - 1
```

**One pipe.** The partner closes a pipe; its height is one above the tallest pipe inside, and the similarity factor scales the arc.

```nim
          let pipeHeight = innerHeight + 1
          let span = partner - left
          let total = innerCost + float(span) +
                      float(pipeHeight) * (2.0 + float(span) * inverseRadius) + restCost
```

**Best window.** Every cut is a window of `N` positions; the answer is the smallest one.

```nim
  for start in 0..<locationCount:
    let windowCost = costMatrix[start * doubledCount + (start + locationCount - 1)]
    if windowCost < result:
      result = windowCost
```

**Output.** Values are rounded to hundredths by hand and buffered before one write.

```nim
proc formatHundredths(value: float): string =
  let cents = int(value * 100.0 + 0.5)
  result = $(cents div 100)
  result.add '.'
  let fraction = cents mod 100
  if fraction < 10:
    result.add '0'
  result.add $fraction
```

## Complexity

Let `N` be the number of locations in one case.

| Phase | Time | Space |
|---|---|---|
| Input read | `O(total input)` | `O(total input)` |
| Interval DP | `O(N^3)` per case | `O(N^2)` |
| Output | `O(test cases)` | one block buffer |

| Measure | Big O |
|---|---|
| Time | `O(N^3)` per case |
| Space | `O(N^2)` |

A matching-and-heights search is exponential, while the interval DP fills each of the `O(N^2)` intervals with one pass over its `O(N)` partners.
