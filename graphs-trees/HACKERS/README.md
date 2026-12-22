# HACKERS — Hackers (SPOJ)

<https://www.spoj.com/problems/HACKERS/>

## Problem

A network of computers is joined by bidirectional links, and each link carries an access value. A hacker who controls one computer can cross a link only when their privilege is at least the link's value. Crossing then lets them control the far end. For each hacker, find the smallest privilege that lets them travel from the computer they control to the one they want.

Input holds several test cases. Each starts with a line of three integers `C L H`: the number of computers, links and hackers. Then `L` lines hold `A B V` for one link. Then `H` lines hold `S T` for one hacker. A line with `-1 -1 -1` ends the input. For each test case, output one line with `H` integers: the minimum privilege per hacker, in input order.

| Item | Bound |
|---|---|
| Computers `C` | 2 to 3000 |
| Links `L` | 1 to 10^5 |
| Hackers `H` | 1 to 10^5 |
| Access value `V` | 1 to 10^9 |
| Judge limit | 5.157 s, 1536 MB, 50000 B source |

The hacker count is the large dimension, so the per-hacker cost must stay near `O(log C)`.

The sample input:

```
5 6 4
1 2 4
1 3 5
2 4 3
2 5 1
3 4 2
4 5 2
3 2
2 4
1 5
3 1
2 1 1
1 2 1
2 1
2 1 3
1 2 1000000000
2 1
2 1
1 2
-1 -1 -1
```

The sample output:

```
2 2 4 4
1
1000000000 1000000000 1000000000
```

## Idea

The answer for a pair is the lowest access value at which the two computers become connected. Picture links as pipes and raise a water level until the two points join. Build a minimum spanning tree with Kruskal, then answer each pair with binary-lifting LCA that carries the largest edge on the path. A query costs `O(log C)` steps. A fresh search per hacker, or a binary search over values per hacker, repeats work that the tree already removes.

## Why It Works

1. Every path has a bottleneck: its largest link value. The hacker needs the smallest bottleneck over all paths.
2. A minimum spanning tree keeps the smallest bottleneck between every pair of vertices.
3. Kruskal adds links from lightest to heaviest, so each pair first connects at the lowest possible value.
4. The tree path between two computers is unique, so its largest edge is the answer.
5. Binary lifting stores the largest edge over blocks of `2^k` upward steps, and `O(log C)` blocks cover any path.
6. Taking the maximum over those blocks gives the pair's bottleneck.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `Link` | one link: access value plus two endpoints |
| `parent` | union-find root array |
| `treeAdj` | adjacency list of the spanning tree |
| `depth` | distance in edges from the tree root |
| `upTable` | `2^k`-th ancestor of each computer |
| `maxTable` | largest edge over `2^k` upward steps |

The table names the quantities the tree walk carries.

A script trace on the first sample test case:

```
links sorted by access: (2,5,1) (3,4,2) (4,5,2) (2,4,3) (1,2,4) (1,3,5)
tree: 1-2(4)  2-5(1)  5-4(2)  4-3(2)
query 3->2: 3-4(2), 4-5(2), 5-2(1)  -> max 2
query 1->5: 1-2(4), 2-5(1)          -> max 4
```

These match the sample's first output line `2 2 4 4`.

## Code

**Integer scanner.** It reads the optional sign, then the digits, and skips any separator.

```nim
proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9') and data[pos] != '-':
    pos += 1
  var sign = 1
  if pos < data.len and data[pos] == '-':
    sign = -1
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  return sign * value
```

The sign branch keeps the `-1` terminator from being read as `1`. Spaces, tabs, CRLF and blank lines all count as separators.

**Union-find root.** Path halving keeps each lookup near constant.

```nim
proc findRoot(node: int): int =
  var root = node
  while parent[root] != root:
    root = parent[root]
  var current = node
  while parent[current] != root:
    let nextNode = parent[current]
    parent[current] = root
    current = nextNode
  return root
```

The first loop finds the root, the second compresses the walked path.

**Kruskal.** Links are already sorted, so the first connecting edges form the tree.

```nim
  var joined = 0
  for index in 0..<linkCount:
    let rootFirst = findRoot(links[index].firstEnd)
    let rootSecond = findRoot(links[index].secondEnd)
    if rootFirst != rootSecond:
      parent[rootFirst] = rootSecond
      treeAdj[links[index].firstEnd].add((links[index].secondEnd, links[index].access))
      treeAdj[links[index].secondEnd].add((links[index].firstEnd, links[index].access))
      joined += 1
      if joined == computerCount - 1:
        break
```

The early break stops after `C - 1` tree edges.

**Ancestor tables.** Each level doubles the jump and keeps the largest edge on it.

```nim
  for level in 1..<logLevels:
    for node in 1..computerCount:
      let middle = upTable[level - 1][node]
      upTable[level][node] = upTable[level - 1][middle]
      var best = maxTable[level - 1][node]
      if maxTable[level - 1][middle] > best:
        best = maxTable[level - 1][middle]
      maxTable[level][node] = best
```

A block of length `2^level` splits into two halves, and the answer is their maximum.

**Path maximum.** Level the deeper node, then climb both nodes together.

```nim
proc pathMaximum(first, second: int): int =
  var high = first
  var low = second
  if depth[high] < depth[low]:
    let swapNode = high
    high = low
    low = swapNode
  result = 0
  var difference = depth[high] - depth[low]
  var level = 0
  while difference > 0:
    if (difference and 1) == 1:
      if maxTable[level][high] > result:
        result = maxTable[level][high]
      high = upTable[level][high]
    difference = difference shr 1
    level += 1
  if high == low:
    return result
  var levelDown = logLevels - 1
  while levelDown >= 0:
    if upTable[levelDown][high] != upTable[levelDown][low]:
      if maxTable[levelDown][high] > result:
        result = maxTable[levelDown][high]
      if maxTable[levelDown][low] > result:
        result = maxTable[levelDown][low]
      high = upTable[levelDown][high]
      low = upTable[levelDown][low]
    levelDown -= 1
  if maxTable[0][high] > result:
    result = maxTable[0][high]
  if maxTable[0][low] > result:
    result = maxTable[0][low]
  return result
```

The two final checks add the edges into the lowest common ancestor.

**Output.** Answers accumulate in one buffer per test case.

```nim
  for index in 0..<hackerCount:
    let source = nextInt(inputData, scanPos)
    let target = nextInt(inputData, scanPos)
    if index > 0:
      appendOutput(" ")
    appendOutput($pathMaximum(source, target))
  appendOutput("\n")
```

Spaces sit between answers, and one newline closes each test case.

## Complexity

Per test case, with `C` computers, `L` links and `H` hackers:

| Phase | Time | Space |
|---|---|---|
| Read | `O(input bytes)` | `O(input bytes)` |
| Sort links | `O(L log L)` | `O(L)` |
| Kruskal | `O(L α(C))` | `O(C)` |
| Table build | `O(C log C)` | `O(C log C)` |
| Queries | `O(H log C)` | `O(1)` extra |
| Output | `O(H · digits)` | `O(block buffer)` |

The table shows the sort and the query loop as the dominant terms.

| Measure | Big O |
|---|---|
| Time | `O(L log L + (C + H) log C)` |
| Space | `O(L + C log C + input bytes)` |

A per-hacker binary search over values with a connectivity search is `O(H log L (C + L))`, which is why the spanning tree pays off.
