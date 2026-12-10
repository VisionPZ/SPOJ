var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(): int =
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    scanPos += 1
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + int(inputData[scanPos]) - 48
    scanPos += 1
  return value

var outputBuffer = ""

while true:
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    scanPos += 1
  if scanPos >= inputData.len:
    break
  let nodeCount = nextInt()
  if nodeCount <= 0:
    break

  var head = newSeq[int](nodeCount + 1)
  for index in 0 .. nodeCount:
    head[index] = -1
  var edgeTo = newSeq[int](2 * nodeCount + 2)
  var edgeNext = newSeq[int](2 * nodeCount + 2)
  var edgeCount = 0
  for _ in 0 .. nodeCount - 2:
    let a = nextInt()
    let b = nextInt()
    edgeTo[edgeCount] = b
    edgeNext[edgeCount] = head[a]
    head[a] = edgeCount
    edgeCount += 1
    edgeTo[edgeCount] = a
    edgeNext[edgeCount] = head[b]
    head[b] = edgeCount
    edgeCount += 1

  var parent = newSeq[int](nodeCount + 1)
  var order = newSeq[int](nodeCount)
  var stack = newSeq[int](nodeCount)
  var stackTop = 0
  var orderCount = 0
  parent[1] = 0
  stack[stackTop] = 1
  stackTop += 1
  while stackTop > 0:
    stackTop -= 1
    let u = stack[stackTop]
    order[orderCount] = u
    orderCount += 1
    var edge = head[u]
    while edge != -1:
      let w = edgeTo[edge]
      if w != parent[u]:
        parent[w] = u
        stack[stackTop] = w
        stackTop += 1
      edge = edgeNext[edge]

  var excluded = newSeq[int](nodeCount + 1)
  var included = newSeq[int](nodeCount + 1)
  for position in countdown(orderCount - 1, 0):
    let u = order[position]
    included[u] += 1
    var edge = head[u]
    while edge != -1:
      let w = edgeTo[edge]
      if w != parent[u]:
        included[u] += min(excluded[w], included[w])
        excluded[u] += included[w]
      edge = edgeNext[edge]

  let answer = min(excluded[1], included[1])
  var digits: array[16, char]
  var digitCount = 0
  var value = answer
  if value == 0:
    digits[digitCount] = '0'
    digitCount += 1
  while value > 0:
    digits[digitCount] = char(48 + value mod 10)
    digitCount += 1
    value = value div 10
  while digitCount > 0:
    digitCount -= 1
    outputBuffer.add digits[digitCount]
  outputBuffer.add '\n'

stdout.write outputBuffer
