# IMPORT — Galactic Import (SPOJ)

https://www.spoj.com/problems/IMPORT

## Problem

A galaxy has up to 26 planets, each with a known export value. Some pairs are connected by shipping lines. Earth can connect freely to any planet marked with `*`. Each intermediate planet along a shipping route keeps 5% of the shipment, so after *k* hops only 0.95^k of the original value reaches Earth. Read multiple galaxy descriptions until EOF. For each one, output the letter of the planet whose export delivers the highest value to Earth, breaking ties alphabetically.

**Input** — One or more galaxy descriptions. Each begins with N (1 ≤ N ≤ 26). The next N lines each contain: a letter, a space, a value in `d.dd` format, a space, and an adjacency string (letters `A`-`Z` for shipping lines, `*` for ThrustoZoom to Earth). At least one planet per galaxy has `*`.

**Output** — One line per galaxy: `Import from P`.

| Constraint | Limit |
|---|---|
| Planets per galaxy | 1 ≤ N ≤ 26 |
| Export value | 0.01 ≤ v < 10.00 |
| Judge time limit | 3000 ms |
| Memory limit | ~ 10 MB |

### Sample

```
1
F 0.81 *
5
E 0.01 *A
D 0.01 A*
C 0.01 *A
A 1.00 EDCB
B 0.01 A*
10
S 2.23 Q*
A 9.76 C
K 5.88 MI
E 7.54 GC
M 5.01 OK
G 7.43 IE
I 6.09 KG
C 8.42 EA
O 4.55 QM
Q 3.21 SO
```

```
Import from F
Import from A
Import from A
```

## Idea

Each planet with `*` acts as a duty-free gateway to Earth. Walk outward from every such gateway over the planet graph, counting hops. For each planet, the best value to Earth is its export value times 0.95 raised to the shortest hop count to any `*`-planet. Pick the planet with the highest adjusted value and the alphabetically smallest name. At most 26 planets and one BFS per `*`-planet, so the graph fits in a fixed-size array and each BFS runs in O(N + E).

## Why It Works

1. Earth connects to a `*`-planet at distance 0 (no fee). From there, each edge to another planet adds one hop and costs 5% of the shipment's current value.
2. Two `*`-planets can reach each other, but BFS from every `*`-planet and taking the minimum hop count finds the shortest path from any planet to any gateway.
3. Adjacency strings may list letters not present in the current galaxy. Those references are skipped because `letterToIndex` is `-1` for absent letters.

Worked example (first galaxy from the sample):

| Planet | Value | Adjacency | Star? | Distance to * | Adjusted value |
|--------|-------|-----------|-------|---------------|----------------|
| F | 0.81 | * | yes | 0 | 0.81 × 0.95^0 = 0.81 |

F is the only planet, it has `*`, so Earth gets the full 0.81.

## Code

```nim
import strutils, math
const shippingFee = 0.95
```

Imports and the 5% fee constant. Only `strutils` for `splitWhitespace` and `parseFloat`, and `math` for `pow`.

```nim
var tokens: seq[string]
var tokenPos = 0
proc readMore(): bool =
  var line = ""
  if not stdin.readLine(line): return false
  for t in line.splitWhitespace():
    tokens.add(t)
  return true
proc nextToken(): string =
  while tokenPos >= tokens.len:
    tokens.setLen(0)
    tokenPos = 0
    if not readMore(): return ""
  result = tokens[tokenPos]
  tokenPos += 1
```

Bulk token reader. Fills tokens one line at a time and advances an index pointer instead of deleting from the start.

```nim
proc solveGalaxy(): bool =
  let nStr = nextToken()
  if nStr == "": return false
  let n = parseInt(nStr)
  var value: array[26, float64]
  var adjacency: array[26, seq[int]]
  var earthPortals: seq[int]
  var letterToIndex: array[26, int]
  var planetLetters: seq[char]
  for i in 0 ..< 26:
    letterToIndex[i] = -1
```

Galaxy header. `letterToIndex` maps a capital letter's byte offset to the 0-based planet index; -1 means the letter is not in this galaxy.

```nim
  for i in 0 ..< n:
    let name = nextToken()[0]
    let vStr = nextToken()
    let pos = ord(name) - ord('A')
    var adjStr = ""
    if tokenPos < tokens.len:
      adjStr = nextToken()
    letterToIndex[pos] = i
    planetLetters.add(name)
    value[i] = parseFloat(vStr)
    for ch in adjStr:
      if ch == '*':
        earthPortals.add(i)
      else:
        let neighborPos = ord(ch) - ord('A')
        adjacency[i].add(neighborPos)
```

Parse one planet line. A planet with no adjacency tokens gets an empty string, which the `for ch in adjStr` loop skips. `*` marks the planet as a gateway (distance 0 to Earth). Other letters become neighbor positions.

```nim
  var bestDistance: array[26, int]
  for i in 0 ..< n:
    bestDistance[i] = 1000
  for portal in earthPortals:
    var seen: array[26, bool]
    var queue: seq[int] = @[portal]
    seen[portal] = true
    var distance: array[26, int]
    distance[portal] = 0
    var readPos = 0
    while readPos < queue.len:
      let current = queue[readPos]
      readPos += 1
      for neighborPos in adjacency[current]:
        let neighbor = letterToIndex[neighborPos]
        if neighbor >= 0 and not seen[neighbor]:
          seen[neighbor] = true
          distance[neighbor] = distance[current] + 1
          queue.add(neighbor)
    for i in 0 ..< n:
      if seen[i] and distance[i] < bestDistance[i]:
        bestDistance[i] = distance[i]
```

BFS from every `*`-planet. For each gateway, compute the shortest hop count to every reachable planet. Keep the minimum distance per planet across all gateways. Skip neighbor letters not in this galaxy (letterToIndex = -1).

```nim
  var bestPlanet = 0
  var bestAdjusted = -1.0
  for i in 0 ..< n:
    let adjusted = value[i] * pow(shippingFee, float64(bestDistance[i]))
    if adjusted > bestAdjusted + 1e-12 or (abs(adjusted - bestAdjusted) < 1e-12 and planetLetters[i] < planetLetters[bestPlanet]):
      bestAdjusted = adjusted
      bestPlanet = i
  echo "Import from ", planetLetters[bestPlanet]
  return true
```

Score each planet: value × 0.95^distance. Pick the highest score; on a tie (within 1e-12), pick the alphabetically earlier letter.

```nim
while solveGalaxy():
  discard
```

Loop over galaxy descriptions until EOF.

## Complexity

| Phase | Time | Space |
|-------|------|-------|
| Parse input | O(K) | O(K) tokens |
| BFS per `*`-planet | O(P × (N + E)) | O(N) distance arrays |
| Pick best planet | O(N) | O(1) |

P is the number of `*`-planets (≤ N ≤ 26). Total time is O(N × (N + E)), which is negligible for the tiny graph. A naive O(V×(V+E)) search from every planet would be no slower for N ≤ 26, but the single-BFS-from-each-portal structure keeps the intent clear.