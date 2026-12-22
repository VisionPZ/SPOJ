{.push checks: off.}
{.passC: "-O3".}

const
  maxNodes = 100000
  maxAdj = 200000
  inputBufSize = 1 shl 18
  outputBufSize = 1 shl 18
  flushMargin = 64
  firstDigitCode = 48

var
  inputBuf: array[inputBufSize, char]
  inputPos: int
  inputLen: int
  outputBuf: array[outputBufSize, char]
  outputPos: int
  edgeU: array[maxNodes, int32]
  edgeV: array[maxNodes, int32]
  degree: array[maxNodes + 1, int32]
  headOffset: array[maxNodes + 2, int32]
  writePos: array[maxNodes + 1, int32]
  adjList: array[maxAdj, int32]
  parentNode: array[maxNodes + 1, int32]
  distFirst: array[maxNodes + 1, int32]
  queueNode: array[maxNodes, int32]
  queueDist: array[maxNodes, int32]

proc refillInput(): bool =
  inputPos = 0
  inputLen = readBuffer(stdin, addr inputBuf[0], inputBufSize)
  result = inputLen > 0

proc nextByte(ch: var char): bool {.inline.} =
  if inputPos >= inputLen:
    if not refillInput():
      return false
  ch = inputBuf[inputPos]
  inc inputPos
  return true

proc readNextInt(parsed: var int): bool =
  var ch = '\0'
  while true:
    if not nextByte(ch):
      return false
    if ch > ' ':
      break
  var acc = 0
  while ch >= '0' and ch <= '9':
    acc = acc * 10 + (ord(ch) - firstDigitCode)
    if not nextByte(ch):
      break
  parsed = acc
  return true

proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0

proc writeInt64(value: int64) =
  if value == 0'i64:
    outputBuf[outputPos] = '0'
    inc outputPos
    return
  var revDigits: array[24, char]
  var digitCount = 0
  var rem = value
  while rem > 0'i64:
    let quot = rem div 10'i64
    revDigits[digitCount] = char(firstDigitCode + int(rem - quot * 10'i64))
    inc digitCount
    rem = quot
  while digitCount > 0:
    dec digitCount
    outputBuf[outputPos] = revDigits[digitCount]
    inc outputPos

proc writeCaseLine(caseNum: int, strength: int64) =
  if outputPos + flushMargin > outputBufSize:
    flushOutput()
  outputBuf[outputPos] = 'C'
  outputBuf[outputPos + 1] = 'a'
  outputBuf[outputPos + 2] = 's'
  outputBuf[outputPos + 3] = 'e'
  outputBuf[outputPos + 4] = ' '
  outputPos += 5
  writeInt64(int64(caseNum))
  outputBuf[outputPos] = ':'
  outputBuf[outputPos + 1] = ' '
  outputPos += 2
  writeInt64(strength)
  outputBuf[outputPos] = '\n'
  inc outputPos

proc sumEccentricities(nodeCount: int): int64 =
  if nodeCount <= 1:
    return 0'i64
  for nodeIdx in 1 .. nodeCount:
    degree[nodeIdx] = 0'i32
  let edgeCount = nodeCount - 1
  for edgeIdx in 0 ..< edgeCount:
    var nodeU = 0
    var nodeV = 0
    discard readNextInt(nodeU)
    discard readNextInt(nodeV)
    edgeU[edgeIdx] = int32(nodeU)
    edgeV[edgeIdx] = int32(nodeV)
    inc degree[nodeU]
    inc degree[nodeV]

  var offset = 0'i32
  for nodeIdx in 1 .. nodeCount:
    headOffset[nodeIdx] = offset
    writePos[nodeIdx] = offset
    offset += degree[nodeIdx]
  headOffset[nodeCount + 1] = offset

  for edgeIdx in 0 ..< edgeCount:
    let nodeU = int(edgeU[edgeIdx])
    let nodeV = int(edgeV[edgeIdx])
    let posU = int(writePos[nodeU])
    adjList[posU] = int32(nodeV)
    writePos[nodeU] = int32(posU + 1)
    let posV = int(writePos[nodeV])
    adjList[posV] = int32(nodeU)
    writePos[nodeV] = int32(posV + 1)

  parentNode[1] = 0'i32
  queueNode[0] = 1'i32
  var headIdx = 0
  var tailIdx = 1
  while headIdx < tailIdx:
    let currNode = int(queueNode[headIdx])
    let currParent = parentNode[currNode]
    let startEdge = int(headOffset[currNode])
    let endEdge = int(headOffset[currNode + 1])
    for adjIdx in startEdge ..< endEdge:
      let nextNode = adjList[adjIdx]
      if nextNode != currParent:
        let nextIdx = int(nextNode)
        parentNode[nextIdx] = int32(currNode)
        queueNode[tailIdx] = nextNode
        inc tailIdx
    inc headIdx
  let endFirst = int(queueNode[tailIdx - 1])

  parentNode[endFirst] = 0'i32
  distFirst[endFirst] = 0'i32
  queueNode[0] = int32(endFirst)
  queueDist[0] = 0'i32
  headIdx = 0
  tailIdx = 1
  while headIdx < tailIdx:
    let currNode = int(queueNode[headIdx])
    let currParent = parentNode[currNode]
    let nextDist = queueDist[headIdx] + 1'i32
    let startEdge = int(headOffset[currNode])
    let endEdge = int(headOffset[currNode + 1])
    for adjIdx in startEdge ..< endEdge:
      let nextNode = adjList[adjIdx]
      if nextNode != currParent:
        let nextIdx = int(nextNode)
        parentNode[nextIdx] = int32(currNode)
        distFirst[nextIdx] = nextDist
        queueNode[tailIdx] = nextNode
        queueDist[tailIdx] = nextDist
        inc tailIdx
    inc headIdx
  let endSecond = int(queueNode[tailIdx - 1])

  var sumEcc = int64(distFirst[endSecond])
  parentNode[endSecond] = 0'i32
  queueNode[0] = int32(endSecond)
  queueDist[0] = 0'i32
  headIdx = 0
  tailIdx = 1
  while headIdx < tailIdx:
    let currNode = int(queueNode[headIdx])
    let currParent = parentNode[currNode]
    let nextDist = queueDist[headIdx] + 1'i32
    let startEdge = int(headOffset[currNode])
    let endEdge = int(headOffset[currNode + 1])
    for adjIdx in startEdge ..< endEdge:
      let nextNode = adjList[adjIdx]
      if nextNode != currParent:
        let nextIdx = int(nextNode)
        parentNode[nextIdx] = int32(currNode)
        let firstDist = distFirst[nextIdx]
        if nextDist > firstDist:
          sumEcc += int64(nextDist)
        else:
          sumEcc += int64(firstDist)
        queueNode[tailIdx] = nextNode
        queueDist[tailIdx] = nextDist
        inc tailIdx
    inc headIdx
  result = sumEcc

proc main() =
  var testCount = 0
  if not readNextInt(testCount):
    return
  for caseNum in 1 .. testCount:
    var nodeCountFirst = 0
    var nodeCountSecond = 0
    discard readNextInt(nodeCountFirst)
    discard readNextInt(nodeCountSecond)
    let sumEccFirst = sumEccentricities(nodeCountFirst)
    let sumEccSecond = sumEccentricities(nodeCountSecond)
    let strength = int64(nodeCountSecond) * sumEccFirst +
                   int64(nodeCountFirst) * sumEccSecond +
                   int64(nodeCountFirst) * int64(nodeCountSecond)
    writeCaseLine(caseNum, strength)
  flushOutput()

main()
