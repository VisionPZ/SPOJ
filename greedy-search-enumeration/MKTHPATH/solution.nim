{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17
const maxNodes = 50
const maxK = 205
const maxCandidates = 12000
const unreachableCost = 1000000000

type
  PathData = object
    cost: int
    len: int
    branchIdx: int
    nodes: array[maxNodes, uint8]

  Edge = object
    other: int
    weight: int

var inputData = readAll(stdin)
var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return value

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

var edgeWeight: array[maxNodes + 1, array[maxNodes + 1, int]]
var outAdj: array[maxNodes + 1, array[maxNodes, Edge]]
var outDeg: array[maxNodes + 1, int]
var inAdj: array[maxNodes + 1, array[maxNodes, Edge]]
var inDeg: array[maxNodes + 1, int]

var accepted: array[maxK, PathData]
var acceptedCount = 0

var candPool: array[maxCandidates, PathData]
var candCount = 0
var heap: array[maxCandidates, int]
var heapLen = 0

var distToGoal: array[maxNodes + 1, int]
var settled: array[maxNodes + 1, bool]

proc pathLess(aId: int, bId: int): bool =
  if candPool[aId].cost != candPool[bId].cost:
    return candPool[aId].cost < candPool[bId].cost
  let la = candPool[aId].len
  let lb = candPool[bId].len
  let common = if la < lb: la else: lb
  for i in 0 ..< common:
    let va = candPool[aId].nodes[i]
    let vb = candPool[bId].nodes[i]
    if va != vb:
      return va < vb
  return la < lb

proc samePath(a: PathData, b: PathData): bool =
  if a.cost != b.cost or a.len != b.len:
    return false
  for i in 0 ..< a.len:
    if a.nodes[i] != b.nodes[i]:
      return false
  return true

proc heapPush(id: int) =
  var idx = heapLen
  heap[idx] = id
  heapLen += 1
  while idx > 0:
    let parent = (idx - 1) shr 1
    if pathLess(heap[idx], heap[parent]):
      let tmp = heap[idx]
      heap[idx] = heap[parent]
      heap[parent] = tmp
      idx = parent
    else:
      break

proc heapPop(): int =
  result = heap[0]
  heapLen -= 1
  if heapLen == 0:
    return
  heap[0] = heap[heapLen]
  var idx = 0
  while true:
    let left = (idx shl 1) + 1
    let right = left + 1
    var best = idx
    if left < heapLen and pathLess(heap[left], heap[best]):
      best = left
    if right < heapLen and pathLess(heap[right], heap[best]):
      best = right
    if best == idx:
      break
    let tmp = heap[idx]
    heap[idx] = heap[best]
    heap[best] = tmp
    idx = best

proc backwardDijkstra(nodeCount: int, spurNode: int, goalNode: int,
                      forbNodes: uint64, forbSpurEdges: uint64): int =
  for u in 1 .. nodeCount:
    distToGoal[u] = unreachableCost
    settled[u] = false
  distToGoal[goalNode] = 0
  for step in 1 .. nodeCount:
    var chosen = 0
    var bestD = unreachableCost
    for u in 1 .. nodeCount:
      if not settled[u] and ((forbNodes and (1'u64 shl u)) == 0'u64) and distToGoal[u] < bestD:
        bestD = distToGoal[u]
        chosen = u
    if chosen == 0 or chosen == spurNode:
      break
    settled[chosen] = true
    let deg = inDeg[chosen]
    for ei in 0 ..< deg:
      let pred = inAdj[chosen][ei].other
      if settled[pred] or ((forbNodes and (1'u64 shl pred)) != 0'u64):
        continue
      if pred == spurNode and ((forbSpurEdges and (1'u64 shl chosen)) != 0'u64):
        continue
      let nd = bestD + inAdj[chosen][ei].weight
      if nd < distToGoal[pred]:
        distToGoal[pred] = nd
  return distToGoal[spurNode]

while true:
  let nodeCount = nextInt(inputData, scanPos)
  let edgeCount = nextInt(inputData, scanPos)
  let wantedRank = nextInt(inputData, scanPos)
  let startNode = nextInt(inputData, scanPos)
  let goalNode = nextInt(inputData, scanPos)
  if nodeCount == 0 and edgeCount == 0 and wantedRank == 0 and
     startNode == 0 and goalNode == 0:
    break
  if nodeCount < 2 or nodeCount > maxNodes or startNode < 1 or startNode > nodeCount or
     goalNode < 1 or goalNode > nodeCount or startNode == goalNode:
    for ei in 0 ..< edgeCount:
      discard nextInt(inputData, scanPos)
      discard nextInt(inputData, scanPos)
      discard nextInt(inputData, scanPos)
    appendOutput("None\n")
    continue

  for u in 1 .. nodeCount:
    outDeg[u] = 0
    inDeg[u] = 0
    for v in 1 .. nodeCount:
      edgeWeight[u][v] = 0

  for ei in 0 ..< edgeCount:
    let u = nextInt(inputData, scanPos)
    let v = nextInt(inputData, scanPos)
    let w = nextInt(inputData, scanPos)
    if u >= 1 and u <= nodeCount and v >= 1 and v <= nodeCount and u != v and w > 0:
      edgeWeight[u][v] = w

  for u in 1 .. nodeCount:
    for v in 1 .. nodeCount:
      let w = edgeWeight[u][v]
      if w > 0:
        outAdj[u][outDeg[u]] = Edge(other: v, weight: w)
        outDeg[u] += 1
        inAdj[v][inDeg[v]] = Edge(other: u, weight: w)
        inDeg[v] += 1

  acceptedCount = 0
  candCount = 0
  heapLen = 0

  let firstDist = backwardDijkstra(nodeCount, startNode, goalNode, 0'u64, 0'u64)
  if firstDist < unreachableCost:
    var p: PathData
    p.cost = firstDist
    p.branchIdx = 0
    var cur = startNode
    var plen = 0
    p.nodes[plen] = uint8(cur)
    plen += 1
    while cur != goalNode:
      let deg = outDeg[cur]
      for ei in 0 ..< deg:
        let nxt = outAdj[cur][ei].other
        if distToGoal[nxt] < unreachableCost and outAdj[cur][ei].weight + distToGoal[nxt] == distToGoal[cur]:
          cur = nxt
          p.nodes[plen] = uint8(cur)
          plen += 1
          break
    p.len = plen
    accepted[0] = p
    acceptedCount = 1

    while acceptedCount < wantedRank:
      let prevIdx = acceptedCount - 1
      let prevLen = accepted[prevIdx].len
      var rootCost = 0
      var forbNodes = 0'u64
      for i in 0 ..< prevLen - 1:
        let spurNode = int(accepted[prevIdx].nodes[i])
        if i >= accepted[prevIdx].branchIdx:
          var forbEdges = 0'u64
          for q in 0 ..< acceptedCount:
            if accepted[q].len > i + 1:
              var match = true
              for t in 0 .. i:
                if accepted[q].nodes[t] != accepted[prevIdx].nodes[t]:
                  match = false
                  break
              if match:
                forbEdges = forbEdges or (1'u64 shl int(accepted[q].nodes[i + 1]))
          let spurDist = backwardDijkstra(nodeCount, spurNode, goalNode, forbNodes, forbEdges)
          if spurDist < unreachableCost:
            let cid = candCount
            candCount += 1
            candPool[cid].cost = rootCost + spurDist
            candPool[cid].branchIdx = i
            for t in 0 .. i:
              candPool[cid].nodes[t] = accepted[prevIdx].nodes[t]
            var plen = i + 1
            var cur = spurNode
            while cur != goalNode:
              let deg = outDeg[cur]
              for ei in 0 ..< deg:
                let nxt = outAdj[cur][ei].other
                if ((forbNodes and (1'u64 shl nxt)) != 0'u64):
                  continue
                if cur == spurNode and ((forbEdges and (1'u64 shl nxt)) != 0'u64):
                  continue
                if distToGoal[nxt] < unreachableCost and outAdj[cur][ei].weight + distToGoal[nxt] == distToGoal[cur]:
                  cur = nxt
                  candPool[cid].nodes[plen] = uint8(cur)
                  plen += 1
                  break
            candPool[cid].len = plen
            heapPush(cid)
        forbNodes = forbNodes or (1'u64 shl spurNode)
        rootCost += edgeWeight[spurNode][int(accepted[prevIdx].nodes[i + 1])]

      var gotNext = false
      while heapLen > 0:
        let cid = heapPop()
        if samePath(candPool[cid], accepted[acceptedCount - 1]):
          continue
        accepted[acceptedCount] = candPool[cid]
        acceptedCount += 1
        gotNext = true
        break
      if not gotNext:
        break

  if acceptedCount >= wantedRank:
    let ans = accepted[wantedRank - 1]
    var line = ""
    for i in 0 ..< ans.len:
      if i > 0:
        line.add '-'
      line.add $int(ans.nodes[i])
    appendOutput(line)
    outputBuffer.add '\n'
  else:
    appendOutput("None\n")

stdout.write outputBuffer
outputBuffer.setLen 0
