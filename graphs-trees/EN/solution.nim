{.push checks: off.}
{.passC: "-O3".}

const firstDigitValue = 48

var inputData = ""
var readChunk: array[1 shl 20, char]
while true:
  let chunkLength = readBuffer(stdin, addr readChunk[0], readChunk.len)
  if chunkLength <= 0:
    break
  let previousLength = inputData.len
  inputData.setLen(previousLength + chunkLength)
  copyMem(addr inputData[previousLength], addr readChunk[0], chunkLength)

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  return value

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text

var scanPos = 0

type Graph = object
  head: seq[int]
  to: seq[int]
  nxt: seq[int]
  edgeCount: int

proc initGraph(g: var Graph, vertexCount, edgeCount: int) =
  g.edgeCount = 0
  g.head = newSeq[int](vertexCount + 1)
  for vertex in 0..vertexCount:
    g.head[vertex] = -1
  if edgeCount > 0:
    g.to = newSeq[int](edgeCount)
    g.nxt = newSeq[int](edgeCount)

proc addEdge(g: var Graph, fromVertex, toVertex: int) =
  let edgeIdx = g.edgeCount
  g.to[edgeIdx] = toVertex
  g.nxt[edgeIdx] = g.head[fromVertex]
  g.head[fromVertex] = edgeIdx
  g.edgeCount += 1

var reverseGraph: Graph
var forwardGraph: Graph

var dfsNumber: seq[int]
var dfsOrder: seq[int]
var parent: seq[int]
var semi: seq[int]
var ancestor: seq[int]
var label: seq[int]
var idom: seq[int]
var bucketHead: seq[int]
var bucketNext: seq[int]
var pathNodes: seq[int]
var dfsVertexStack: seq[int]
var dfsEdgeStack: seq[int]
var vertexCount = 0
var dfsCounter = 0

proc dfs(rootVertex: int) =
  var stackTop = 0
  dfsCounter += 1
  dfsNumber[rootVertex] = dfsCounter
  dfsOrder[dfsCounter] = rootVertex
  semi[rootVertex] = dfsCounter
  dfsVertexStack[0] = rootVertex
  dfsEdgeStack[0] = reverseGraph.head[rootVertex]
  while stackTop >= 0:
    let edgeIdx = dfsEdgeStack[stackTop]
    if edgeIdx != -1:
      dfsEdgeStack[stackTop] = reverseGraph.nxt[edgeIdx]
      let nextVertex = reverseGraph.to[edgeIdx]
      if dfsNumber[nextVertex] == 0:
        parent[nextVertex] = dfsVertexStack[stackTop]
        dfsCounter += 1
        dfsNumber[nextVertex] = dfsCounter
        dfsOrder[dfsCounter] = nextVertex
        semi[nextVertex] = dfsCounter
        stackTop += 1
        dfsVertexStack[stackTop] = nextVertex
        dfsEdgeStack[stackTop] = reverseGraph.head[nextVertex]
    else:
      stackTop -= 1

proc compress(vertex: int) =
  var pathTop = 0
  var current = vertex
  while ancestor[ancestor[current]] != 0:
    pathNodes[pathTop] = current
    pathTop += 1
    current = ancestor[current]
  while pathTop > 0:
    pathTop -= 1
    let node = pathNodes[pathTop]
    let parentNode = ancestor[node]
    if semi[label[parentNode]] < semi[label[node]]:
      label[node] = label[parentNode]
    ancestor[node] = ancestor[parentNode]

proc eval(vertex: int): int =
  if ancestor[vertex] == 0:
    return label[vertex]
  compress(vertex)
  return label[vertex]

proc link(vertex, child: int) =
  ancestor[child] = vertex

proc computeDominators(rootVertex: int) =
  for vertex in 0..vertexCount:
    dfsNumber[vertex] = 0
    semi[vertex] = 0
    ancestor[vertex] = 0
    label[vertex] = vertex
    idom[vertex] = 0
    bucketHead[vertex] = -1
    parent[vertex] = 0
  dfsCounter = 0
  dfs(rootVertex)
  var idx = dfsCounter
  while idx >= 2:
    let currentVertex = dfsOrder[idx]
    var edgeIdx = forwardGraph.head[currentVertex]
    while edgeIdx != -1:
      let prevVertex = forwardGraph.to[edgeIdx]
      if dfsNumber[prevVertex] != 0:
        let candidate = eval(prevVertex)
        if semi[candidate] < semi[currentVertex]:
          semi[currentVertex] = semi[candidate]
      edgeIdx = forwardGraph.nxt[edgeIdx]
    let semiVertex = dfsOrder[semi[currentVertex]]
    bucketNext[currentVertex] = bucketHead[semiVertex]
    bucketHead[semiVertex] = currentVertex
    var bucketIdx = bucketHead[currentVertex]
    while bucketIdx != -1:
      let childVertex = bucketIdx
      let candidate = eval(childVertex)
      if semi[childVertex] == semi[candidate]:
        idom[childVertex] = currentVertex
      else:
        idom[childVertex] = candidate
      bucketIdx = bucketNext[childVertex]
    bucketHead[currentVertex] = -1
    if parent[currentVertex] != 0:
      link(parent[currentVertex], currentVertex)
    idx -= 1
  for orderIndex in 2..dfsCounter:
    let currentVertex = dfsOrder[orderIndex]
    if idom[currentVertex] != 0 and idom[currentVertex] != dfsOrder[semi[currentVertex]]:
      idom[currentVertex] = idom[idom[currentVertex]]
  idom[rootVertex] = 0

var caseCount = nextInt(inputData, scanPos)
for caseIndex in 0..<caseCount:
  let planetCount = nextInt(inputData, scanPos)
  let connectionCount = nextInt(inputData, scanPos)
  vertexCount = planetCount
  reverseGraph.initGraph(planetCount, connectionCount)
  forwardGraph.initGraph(planetCount, connectionCount)
  for edgeIndex in 0..<connectionCount:
    let fromPlanet = nextInt(inputData, scanPos)
    let toPlanet = nextInt(inputData, scanPos)
    reverseGraph.addEdge(toPlanet, fromPlanet)
    forwardGraph.addEdge(fromPlanet, toPlanet)
  dfsNumber = newSeq[int](planetCount + 1)
  dfsOrder = newSeq[int](planetCount + 1)
  parent = newSeq[int](planetCount + 1)
  semi = newSeq[int](planetCount + 1)
  ancestor = newSeq[int](planetCount + 1)
  label = newSeq[int](planetCount + 1)
  idom = newSeq[int](planetCount + 1)
  bucketHead = newSeq[int](planetCount + 1)
  bucketNext = newSeq[int](planetCount + 1)
  pathNodes = newSeq[int](planetCount + 1)
  dfsVertexStack = newSeq[int](planetCount + 1)
  dfsEdgeStack = newSeq[int](planetCount + 1)
  computeDominators(planetCount)
  var resultVertex = idom[1]
  if resultVertex == 0:
    resultVertex = planetCount
  appendOutput($resultVertex)
  outputBuffer.add '\n'
stdout.write outputBuffer
