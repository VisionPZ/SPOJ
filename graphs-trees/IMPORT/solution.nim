{.push checks: off.}
{.passC: "-O3".}

import strutils, math
const shippingFee = 0.95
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
  var bestPlanet = 0
  var bestAdjusted = -1.0
  for i in 0 ..< n:
    let adjusted = value[i] * pow(shippingFee, float64(bestDistance[i]))
    if adjusted > bestAdjusted + 1e-12 or (abs(adjusted - bestAdjusted) < 1e-12 and planetLetters[i] < planetLetters[bestPlanet]):
      bestAdjusted = adjusted
      bestPlanet = i
  echo "Import from ", planetLetters[bestPlanet]
  return true

while solveGalaxy():
  discard