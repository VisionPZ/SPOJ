{.push checks: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const maxVertices = 300
const maxEdges = 1000

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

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
  head: array[maxVertices + 1, int]
  to: array[maxEdges * 2 + 1, int]
  nxt: array[maxEdges * 2 + 1, int]
  edgeCount: int

proc initGraph(g: var Graph) =
  g.edgeCount = 0
  for vertex in 0..maxVertices:
    g.head[vertex] = -1

proc addEdge(g: var Graph, fromVertex, toVertex: int) =
  let edgeIdx = g.edgeCount
  g.to[edgeIdx] = toVertex
  g.nxt[edgeIdx] = g.head[fromVertex]
  g.head[fromVertex] = edgeIdx
  g.edgeCount += 1

var reverseGraph: Graph
var forwardGraph: Graph

var dfsNumber: array[maxVertices + 1, int]
var dfsOrder: array[maxVertices + 1, int]
var parent: array[maxVertices + 1, int]
var semi: array[maxVertices + 1, int]
var ancestor: array[maxVertices + 1, int]
var label: array[maxVertices + 1, int]
var idom: array[maxVertices + 1, int]
var bucketHead: array[maxVertices + 1, int]
var bucketNext: array[maxVertices + 1, int]
var vertexCount = 0
var dfsCounter = 0

proc dfs(currentVertex: int) =
  dfsCounter += 1
  dfsNumber[currentVertex] = dfsCounter
  dfsOrder[dfsCounter] = currentVertex
  semi[currentVertex] = dfsCounter
  var edgeIdx = reverseGraph.head[currentVertex]
  while edgeIdx != -1:
    let nextVertex = reverseGraph.to[edgeIdx]
    if dfsNumber[nextVertex] == 0:
      parent[nextVertex] = currentVertex
      dfs(nextVertex)
    edgeIdx = reverseGraph.nxt[edgeIdx]

proc compress(vertex: int) =
  if ancestor[ancestor[vertex]] != 0:
    compress(ancestor[vertex])
    if semi[label[ancestor[vertex]]] < semi[label[vertex]]:
      label[vertex] = label[ancestor[vertex]]
    ancestor[vertex] = ancestor[ancestor[vertex]]

proc eval(vertex: int): int =
  if ancestor[vertex] == 0:
    return label[vertex]
  compress(vertex)
  let anc = ancestor[vertex]
  if anc == 0:
    return label[vertex]
  if semi[label[anc]] >= semi[label[vertex]]:
    return label[vertex]
  return label[anc]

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
        let u = eval(prevVertex)
        if semi[u] < semi[currentVertex]:
          semi[currentVertex] = semi[u]
      edgeIdx = forwardGraph.nxt[edgeIdx]
    let semiVertex = dfsOrder[semi[currentVertex]]
    bucketNext[currentVertex] = bucketHead[semiVertex]
    bucketHead[semiVertex] = currentVertex
    var bucketIdx = bucketHead[currentVertex]
    while bucketIdx != -1:
      let childVertex = bucketIdx
      let u = eval(childVertex)
      if semi[childVertex] == semi[u]:
        idom[childVertex] = currentVertex
      else:
        idom[childVertex] = u
      bucketIdx = bucketNext[childVertex]
    bucketHead[currentVertex] = -1
    if parent[currentVertex] != 0:
      link(parent[currentVertex], currentVertex)
    idx -= 1
  for idx in 2..dfsCounter:
    let w = dfsOrder[idx]
    if idom[w] != 0 and idom[w] != dfsOrder[semi[w]]:
      idom[w] = idom[idom[w]]
  idom[rootVertex] = 0

var caseCount = nextInt(inputData, scanPos)
for caseIndex in 0..<caseCount:
  var n = nextInt(inputData, scanPos)
  var m = nextInt(inputData, scanPos)
  reverseGraph.initGraph()
  forwardGraph.initGraph()
  vertexCount = n
  for edgeIndex in 0..<m:
    let u = nextInt(inputData, scanPos)
    let v = nextInt(inputData, scanPos)
    reverseGraph.addEdge(v, u)
    forwardGraph.addEdge(u, v)
  let rootVertex = n
  computeDominators(rootVertex)
  let kashyyykVertex = 1
  var resultVertex = idom[kashyyykVertex]
  if resultVertex == 0:
    resultVertex = n
  appendOutput($resultVertex)
  outputBuffer.add '\n'
stdout.write outputBuffer