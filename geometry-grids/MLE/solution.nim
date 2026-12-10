{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int): int64 =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9') and data[pos] != '-':
    pos += 1
  var negative = false
  if pos < data.len and data[pos] == '-':
    negative = true
    pos += 1
  var value: int64 = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int64(int(data[pos]) - 48)
    pos += 1
  if negative:
    return -value
  return value

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

var pointX = newSeq[int32]()
var pointY = newSeq[int32]()
var order = newSeq[int]()
var nodeX = newSeq[int32]()
var nodeY = newSeq[int32]()
var nodeOriginal = newSeq[int32]()
var nodeAxis = newSeq[int8]()
var nodeLeft = newSeq[int32]()
var nodeRight = newSeq[int32]()

proc lessByX(leftIndex, rightIndex: int): bool {.inline.} =
  if pointX[leftIndex] != pointX[rightIndex]:
    return pointX[leftIndex] < pointX[rightIndex]
  if pointY[leftIndex] != pointY[rightIndex]:
    return pointY[leftIndex] < pointY[rightIndex]
  return leftIndex < rightIndex

proc lessByY(leftIndex, rightIndex: int): bool {.inline.} =
  if pointY[leftIndex] != pointY[rightIndex]:
    return pointY[leftIndex] < pointY[rightIndex]
  if pointX[leftIndex] != pointX[rightIndex]:
    return pointX[leftIndex] < pointX[rightIndex]
  return leftIndex < rightIndex

proc selectByX(lo, hi, kth: int) =
  var left = lo
  var right = hi
  while left < right:
    let middle = (left + right) shr 1
    let first = order[left]
    let second = order[middle]
    let third = order[right]
    var pivot = second
    if lessByX(first, second):
      if lessByX(second, third):
        pivot = second
      elif lessByX(first, third):
        pivot = third
      else:
        pivot = first
    else:
      if lessByX(first, third):
        pivot = first
      elif lessByX(second, third):
        pivot = third
      else:
        pivot = second
    var i = left
    var j = right
    while i <= j:
      while lessByX(order[i], pivot): i += 1
      while lessByX(pivot, order[j]): j -= 1
      if i <= j:
        let temp = order[i]
        order[i] = order[j]
        order[j] = temp
        i += 1
        j -= 1
    if kth <= j:
      right = j
    elif kth >= i:
      left = i
    else:
      return

proc selectByY(lo, hi, kth: int) =
  var left = lo
  var right = hi
  while left < right:
    let middle = (left + right) shr 1
    let first = order[left]
    let second = order[middle]
    let third = order[right]
    var pivot = second
    if lessByY(first, second):
      if lessByY(second, third):
        pivot = second
      elif lessByY(first, third):
        pivot = third
      else:
        pivot = first
    else:
      if lessByY(first, third):
        pivot = first
      elif lessByY(second, third):
        pivot = third
      else:
        pivot = second
    var i = left
    var j = right
    while i <= j:
      while lessByY(order[i], pivot): i += 1
      while lessByY(pivot, order[j]): j -= 1
      if i <= j:
        let temp = order[i]
        order[i] = order[j]
        order[j] = temp
        i += 1
        j -= 1
    if kth <= j:
      right = j
    elif kth >= i:
      left = i
    else:
      return

proc buildTree(lo, hi: int): int32 =
  if lo > hi:
    return -1
  let firstIndex = order[lo]
  var lowX = pointX[firstIndex]
  var highX = lowX
  var lowY = pointY[firstIndex]
  var highY = lowY
  for position in lo + 1 .. hi:
    let index = order[position]
    if pointX[index] < lowX: lowX = pointX[index]
    if pointX[index] > highX: highX = pointX[index]
    if pointY[index] < lowY: lowY = pointY[index]
    if pointY[index] > highY: highY = pointY[index]
  let middle = (lo + hi) shr 1
  let useX = (highX - lowX) >= (highY - lowY)
  if useX:
    selectByX(lo, hi, middle)
  else:
    selectByY(lo, hi, middle)
  let nodeIndex = middle
  let pointIndex = order[nodeIndex]
  nodeX[nodeIndex] = pointX[pointIndex]
  nodeY[nodeIndex] = pointY[pointIndex]
  nodeOriginal[nodeIndex] = int32(pointIndex)
  nodeAxis[nodeIndex] = int8(if useX: 0 else: 1)
  nodeLeft[nodeIndex] = buildTree(lo, middle - 1)
  nodeRight[nodeIndex] = buildTree(middle + 1, hi)
  return int32(nodeIndex)

proc nearestDistance(root: int32, queryX, queryY: int64, selfIndex: int32): int64 =
  var best = high(int64)
  var stackNode: array[128, int32]
  var stackBound: array[128, int64]
  var depth = 0
  var node = root
  while true:
    if node >= 0:
      let index = int(node)
      let deltaX = queryX - int64(nodeX[index])
      let deltaY = queryY - int64(nodeY[index])
      let distance = deltaX * deltaX + deltaY * deltaY
      if nodeOriginal[index] != selfIndex and distance < best:
        best = distance
      let splitDelta = if nodeAxis[index] == 0: deltaX else: deltaY
      let planeDistance = splitDelta * splitDelta
      var nearChild = nodeLeft[index]
      var farChild = nodeRight[index]
      if splitDelta > 0:
        nearChild = nodeRight[index]
        farChild = nodeLeft[index]
      if farChild >= 0 and planeDistance < best:
        stackNode[depth] = farChild
        stackBound[depth] = planeDistance
        depth += 1
      node = nearChild
    elif depth == 0:
      break
    else:
      depth -= 1
      let pending = stackNode[depth]
      if stackBound[depth] < best:
        node = pending
      else:
        node = -1
  return best

let testCount = int(nextInt(inputData, scanPos))
for testIndex in 0 .. testCount - 1:
  let pointCount = int(nextInt(inputData, scanPos))
  pointX.setLen pointCount
  pointY.setLen pointCount
  order.setLen pointCount
  nodeX.setLen pointCount
  nodeY.setLen pointCount
  nodeOriginal.setLen pointCount
  nodeAxis.setLen pointCount
  nodeLeft.setLen pointCount
  nodeRight.setLen pointCount
  for pointIndex in 0 .. pointCount - 1:
    let xValue = nextInt(inputData, scanPos)
    let yValue = nextInt(inputData, scanPos)
    pointX[pointIndex] = int32(xValue)
    pointY[pointIndex] = int32(yValue)
    order[pointIndex] = pointIndex
  let rootIndex = buildTree(0, pointCount - 1)
  for pointIndex in 0 .. pointCount - 1:
    let bestDistance = nearestDistance(rootIndex, int64(pointX[pointIndex]),
                                       int64(pointY[pointIndex]), int32(pointIndex))
    appendOutput($bestDistance)
    outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
