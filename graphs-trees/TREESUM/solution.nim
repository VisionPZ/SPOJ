{.push checks: off, stackTrace: off, lineTrace: off, assertions: off.}
{.passC: "-O3".}

const modulus = 1000000007'i64
const flushBlockBytes = 1 shl 18
const firstDigitValue = 48

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add ' '

var scanPos = 0

proc nextInt(): int =
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + int(inputData[scanPos]) - firstDigitValue
    inc scanPos
  value

var outputBuffer = ""

proc appendValue(number: int64) =
  outputBuffer.add $number
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

let caseCount = nextInt()

for _ in 0..<caseCount:
  let nodeCount = nextInt()
  let power = nextInt()
  let width = power + 1

  var degree = newSeq[int](nodeCount)
  var edgeFirst = newSeq[int](nodeCount - 1)
  var edgeSecond = newSeq[int](nodeCount - 1)
  for edgeIndex in 0..<(nodeCount - 1):
    let first = nextInt()
    let second = nextInt()
    edgeFirst[edgeIndex] = first
    edgeSecond[edgeIndex] = second
    inc degree[first]
    inc degree[second]

  var offset = newSeq[int](nodeCount + 1)
  for nodeIndex in 0..<nodeCount:
    offset[nodeIndex + 1] = offset[nodeIndex] + degree[nodeIndex]
  var fillPos = newSeq[int](nodeCount)
  var neighbors = newSeq[int](2 * (nodeCount - 1))
  for edgeIndex in 0..<(nodeCount - 1):
    let first = edgeFirst[edgeIndex]
    let second = edgeSecond[edgeIndex]
    neighbors[offset[first] + fillPos[first]] = second
    inc fillPos[first]
    neighbors[offset[second] + fillPos[second]] = first
    inc fillPos[second]

  var parent = newSeq[int](nodeCount)
  for nodeIndex in 0..<nodeCount:
    parent[nodeIndex] = -2
  var order = newSeq[int](nodeCount)
  parent[0] = -1
  order[0] = 0
  var orderLength = 1
  var headPos = 0
  while headPos < orderLength:
    let current = order[headPos]
    inc headPos
    for neighborIndex in offset[current]..<offset[current + 1]:
      let neighbor = neighbors[neighborIndex]
      if parent[neighbor] == -2:
        parent[neighbor] = current
        order[orderLength] = neighbor
        inc orderLength

  var down = newSeq[int64](nodeCount * width)
  var reversePos = orderLength - 1
  while reversePos >= 0:
    let current = order[reversePos]
    let currentBase = current * width
    down[currentBase] = 1
    for neighborIndex in offset[current]..<offset[current + 1]:
      let child = neighbors[neighborIndex]
      if parent[child] == current:
        let childBase = child * width
        var previousChild: int64 = 0
        for term in 0..power:
          let childValue = down[childBase + term]
          down[currentBase + term] =
            (down[currentBase + term] + childValue + previousChild) mod modulus
          previousChild = childValue
    dec reversePos

  var full = newSeq[int64](nodeCount * width)
  for term in 0..power:
    full[term] = down[term]
  for orderPos in 0..<orderLength:
    let current = order[orderPos]
    let currentBase = current * width
    for neighborIndex in offset[current]..<offset[current + 1]:
      let child = neighbors[neighborIndex]
      if parent[child] != current:
        continue
      let childBase = child * width
      var previousDown: int64 = 0
      var previousOutside: int64 = 0
      for term in 0..power:
        let childValue = down[childBase + term]
        let insideValue = (childValue + previousDown) mod modulus
        var outsideValue = (full[currentBase + term] - insideValue) mod modulus
        if outsideValue < 0:
          outsideValue = outsideValue + modulus
        full[childBase + term] =
          (childValue + outsideValue + previousOutside) mod modulus
        previousDown = childValue
        previousOutside = outsideValue

  var stirlingRow = newSeq[int64](width)
  stirlingRow[0] = 1
  for step in 1..power:
    var term = step
    while term >= 1:
      stirlingRow[term] =
        (stirlingRow[term - 1] + int64(term) * stirlingRow[term]) mod modulus
      dec term
    stirlingRow[0] = 0

  var coefficient = newSeq[int64](width)
  var factorial: int64 = 1
  for term in 0..power:
    if term > 0:
      factorial = (factorial * int64(term)) mod modulus
    coefficient[term] = (stirlingRow[term] * factorial) mod modulus

  for nodeIndex in 0..<nodeCount:
    let nodeBase = nodeIndex * width
    var total: int64 = 0
    var previous: int64 = 0
    for term in 0..power:
      let momentValue = full[nodeBase + term]
      let combined = (momentValue + previous) mod modulus
      total = (total + coefficient[term] * combined) mod modulus
      previous = momentValue
    appendValue(total)

  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

stdout.write outputBuffer
