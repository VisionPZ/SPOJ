# COMFUNC — Commuting Functions (SPOJ)

<https://www.spoj.com/problems/COMFUNC/>

## Problem

Two functions commute when applying them in either order gives the same result.
The input is a bijection f on the numbers 1..n, and the task is the
lexicographically smallest function g on the same numbers that commutes with f.

Input: the first line holds the number of test cases t. Each test case has a
line with n, then a line with the n values f(1)..f(n), which form a permutation
of 1..n. Output: for each test case, one line with g(1)..g(n).

| Item | Bound |
|---|---|
| Test cases | t on the first line, count not bounded by the statement |
| n per test | 1 to 200000 |
| f values | a permutation of 1..n |
| Judge limit | 0.307 s, 1536 MB, 50000 B source |

The per-test bound of 200000 elements drives a linear pass per test with a
small divisor sieve.

The sample input:

```
2
10
1 2 3 4 5 6 7 8 9 10
10
2 3 4 5 6 7 8 1 9 10
```

The sample output:

```
1 1 1 1 1 1 1 1 1 1
1 2 3 4 5 6 7 8 9 9
```

## Idea

A bijection is a set of disjoint cycles, and a commuting partner can only send
a cycle of length k into a cycle whose length divides k. Picture a gear with
k teeth: it only meshes with a gear whose tooth count divides k.

The program walks f once to collect the cycles and the smallest element in each
cycle length. It then marks, for every length, the smallest element reachable
from it with a divisor sieve. Last, it rewrites each cycle by following f from
that target.

Each element is touched a constant number of times, plus the sieve over
multiples, so a test costs O(n log n) worst case and O(n) memory. Searching all
n^n candidate functions is hopeless by comparison.

The takeaway: the lexicographic answer comes from one greedy rule per cycle,
not from a search.

## Why It Works

1. A bijection f splits 1..n into disjoint cycles, and f is invertible.
2. Commuting means g(f(x)) = f(g(x)), so by induction g(f^i(x)) = f^i(g(x)).
3. If x sits on a cycle of length k, then f^k(x) = x, so f^k(g(x)) = g(x). The
   cycle length of g(x) divides k.
4. Conversely, pick for each cycle C a target y whose cycle length divides
   |C|, and set g(f^i(p)) = f^i(y) for the smallest p in C. This g commutes
   everywhere.
5. The smallest unassigned position p is the smallest element of its cycle,
   and g(p) is the next undecided entry of the answer. Picking the smallest
   legal target is therefore optimal.

| Term | Meaning |
|---|---|
| `length` | elements in the f-cycle through one position |
| `smallestInLength[d]` | smallest element lying in a cycle of length d |
| `bestValue[k]` | smallest element whose cycle length divides k |
| `resultValue[x]` | the answer g(x) |

The table names the four quantities the program carries.

A script trace for f = [2, 1, 4, 5, 6, 3]:

```
cycle [1, 2] length 2: divisors present [2], smallest per length [(2, 1)] -> g maps [(1, 1), (2, 2)]
cycle [3, 4, 5, 6] length 4: divisors present [2, 4], smallest per length [(2, 1), (4, 3)] -> g maps [(3, 1), (4, 2), (5, 1), (6, 2)]
f = [2, 1, 4, 5, 6, 3]
g = [1, 2, 1, 2, 1, 2]
commutes: f(g(x)) = g(f(x)) holds for every x
```

The 4-cycle has no element smaller than 3, so it folds onto the 2-cycle and
repeats with period 2.

## Code

**Integer scanner.** One pass over the whole input, with no token objects.

```nim
proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  return value
```

It skips any separator, so spaces, tabs, CRLF and blank lines all work. The
scan index only moves forward, so the cost is one pass over the input bytes.

**Cycle walk.** Each unvisited start opens one cycle.

```nim
  for start in 1..size:
    if not seen[start]:
      var length = 0
      var smallest = noValue
      var walker = start
      while not seen[walker]:
        seen[walker] = true
        if walker < smallest:
          smallest = walker
        walker = image[walker]
        length += 1
      walker = start
      for step in 0..<length:
        cycleLength[walker] = length
        walker = image[walker]
      if smallestInLength[length] == noValue:
        usedLengths.add length
      if smallest < smallestInLength[length]:
        smallestInLength[length] = smallest
```

The first walk counts the cycle and finds its smallest element. The second
walk stores the length at every element, so a later lookup is O(1).

**Divisor sieve.** For each length that occurs, mark its multiples.

```nim
  for length in usedLengths:
    var multiple = length
    while multiple <= size:
      if smallestInLength[length] < bestValue[multiple]:
        bestValue[multiple] = smallestInLength[length]
      multiple += length
```

Only distinct cycle lengths are sieved, and their count is O(sqrt n) because
the lengths sum to n. The total work is O(n log n) worst case.

**Cycle rewrite.** The smallest unassigned element starts each remaining cycle.

```nim
  for start in 1..size:
    if resultValue[start] == 0:
      let length = cycleLength[start]
      var walker = start
      var value = bestValue[length]
      for step in 0..<length:
        resultValue[walker] = value
        walker = image[walker]
        value = image[value]
```

Because starts are scanned upward, the first unassigned element is the
smallest of its cycle. The target walks along f at the same pace, so the two
walks stay in step.

**Block output.** Numbers land in one buffer, flushed in large blocks.

```nim
  for index in 1..size:
    appendOutput($resultValue[index])
    if index < size:
      outputBuffer.add ' '
  outputBuffer.add '\n'
```

A space separates neighbors, a newline ends the test case, and the buffer keeps
writes to a few syscalls.

## Complexity

Every phase is linear in n except the divisor sieve.

| Phase | Time | Space |
|---|---|---|
| Read input | O(input bytes) | O(input bytes) |
| Cycle walk | O(n) | O(n) |
| Divisor sieve | O(n log n) worst | O(n) |
| Rewrite cycles | O(n) | O(n) |
| Output | O(n digits) | block buffer |

The table shows the sieve is the only superlinear phase, and it is small.

| Measure | Big O |
|---|---|
| Time | O(n log n) per test |
| Space | O(n) |

Trying every function would cost O(n^n), so the cycle view is the whole gain.
