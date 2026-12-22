{.push checks: off, stackTrace: off, lineTrace: off, assertions: off.}
{.passC: "-O3".}

import algorithm

const flushBlockBytes = 1 shl 18
const coordinateShift = 10000
const coordinateSpan = 20001

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(): int =
  while scanPos < inputData.len and inputData[scanPos] != '-' and
      (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var sign = 1
  if scanPos < inputData.len and inputData[scanPos] == '-':
    sign = -1
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + (int(inputData[scanPos]) - 48)
    inc scanPos
  sign * value

var parent: seq[int] = @[]
var componentSize: seq[int] = @[]

proc findRoot(index: int): int =
  var current = index
  while parent[current] != current:
    parent[current] = parent[parent[current]]
    current = parent[current]
  current

proc unite(first: int, second: int): bool =
  var firstRoot = findRoot(first)
  var secondRoot = findRoot(second)
  if firstRoot == secondRoot:
    return false
  if componentSize[firstRoot] < componentSize[secondRoot]:
    let swapRoot = firstRoot
    firstRoot = secondRoot
    secondRoot = swapRoot
  parent[secondRoot] = firstRoot
  componentSize[firstRoot] += componentSize[secondRoot]
  true

var endpointKeys: seq[int] = @[]
var sortedKeys: seq[int] = @[]
var vertexCount = 0

proc vertexIndex(target: int): int =
  var low = 0
  var high = vertexCount - 1
  while low < high:
    let middle = (low + high) div 2
    if sortedKeys[middle] < target:
      low = middle + 1
    else:
      high = middle
  low

var outputBuffer = ""

proc emit(value: int) =
  outputBuffer.add $value
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

while true:
  let fenceCount = nextInt()
  if fenceCount < 0 or scanPos >= inputData.len:
    break
  let pointCount = fenceCount * 2
  endpointKeys.setLen(pointCount)
  for edgeIndex in 0..<fenceCount:
    let x0 = nextInt()
    let y0 = nextInt()
    let x1 = nextInt()
    let y1 = nextInt()
    endpointKeys[edgeIndex * 2] = (x0 + coordinateShift) * coordinateSpan + (y0 + coordinateShift)
    endpointKeys[edgeIndex * 2 + 1] = (x1 + coordinateShift) * coordinateSpan + (y1 + coordinateShift)
  sortedKeys.setLen(pointCount)
  for index in 0..<pointCount:
    sortedKeys[index] = endpointKeys[index]
  sort(sortedKeys, cmp[int])
  vertexCount = 0
  for index in 0..<pointCount:
    if index == 0 or sortedKeys[index] != sortedKeys[index - 1]:
      sortedKeys[vertexCount] = sortedKeys[index]
      inc vertexCount
  sortedKeys.setLen(vertexCount)
  parent.setLen(vertexCount)
  componentSize.setLen(vertexCount)
  for index in 0..<vertexCount:
    parent[index] = index
    componentSize[index] = 1
  var treeEdges = 0
  for edgeIndex in 0..<fenceCount:
    if unite(vertexIndex(endpointKeys[edgeIndex * 2]), vertexIndex(endpointKeys[edgeIndex * 2 + 1])):
      inc treeEdges
  emit(fenceCount - treeEdges)

stdout.write outputBuffer
outputBuffer.setLen 0
