{.push checks: off.}
{.passC: "-O3".}

const firstDigitCode = 48
const flushBlockBytes = 1 shl 18
const chunkBytes = 1 shl 16
const maxFibIndex = 100000
const maxQueryDigits = 40
const limbCount = 5
const limbBase = 1_000_000_000_000_000_000'i64
const limbDigits = 18
const unrequestedState = -2'i32
const unsolvedState = -1'i32

type
  TrieNode = object
    children: array[10, int32]
    firstMatch: int32
    remaining: int32

var inputData = ""
var readChunk = newString(chunkBytes)
while true:
  let bytesRead = stdin.readBuffer(addr readChunk[0], chunkBytes)
  if bytesRead <= 0:
    break
  let prevLen = inputData.len
  inputData.setLen(prevLen + bytesRead)
  copyMem(addr inputData[prevLen], addr readChunk[0], bytesRead)

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + ord(data[pos]) - firstDigitCode
    pos += 1
  return value

proc makeEmptyNode(): TrieNode =
  result.firstMatch = unrequestedState
  result.remaining = 0

var nodes: seq[TrieNode] = @[]
nodes.add(makeEmptyNode())

var caseCount = nextInt(inputData, scanPos)
var queryNodes = newSeq[int32](caseCount)
var pendingQueries = 0'i32
var walkPath: array[maxQueryDigits + 1, int32]

for caseIdx in 0..<caseCount:
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    scanPos += 1
  var current = 0'i32
  var pathLen = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    let digit = ord(inputData[scanPos]) - firstDigitCode
    scanPos += 1
    if pathLen < maxQueryDigits:
      var nextNode = nodes[current].children[digit]
      if nextNode == 0:
        nextNode = int32(nodes.len)
        nodes.add(makeEmptyNode())
        nodes[current].children[digit] = nextNode
      current = nextNode
      walkPath[pathLen] = current
      pathLen += 1
  if pathLen > 0:
    queryNodes[caseIdx] = current
    if nodes[current].firstMatch == unrequestedState:
      nodes[current].firstMatch = unsolvedState
      pendingQueries += 1
      for depthIdx in 0..<pathLen:
        nodes[walkPath[depthIdx]].remaining += 1
  else:
    queryNodes[caseIdx] = -1

var prevFib: array[limbCount, int64]
var currFib: array[limbCount, int64]
var nextFib: array[limbCount, int64]
var digitBuf: array[limbDigits, int32]
currFib[0] = 1
var topLimb = 0

proc walkFibonacci(fibIndex: int32) =
  var current = 0'i32
  var pathLen = 0
  var answeredHere = 0'i32
  var limbIdx = topLimb
  while limbIdx >= 0 and pathLen < maxQueryDigits:
    var limbVal = currFib[limbIdx]
    var bufLen = 0
    if limbIdx == topLimb:
      if limbVal == 0:
        digitBuf[0] = 0
        bufLen = 1
      else:
        while limbVal > 0:
          let quotient = limbVal div 10
          digitBuf[bufLen] = int32(limbVal - quotient * 10)
          limbVal = quotient
          bufLen += 1
    else:
      for pos in 0..<limbDigits:
        let quotient = limbVal div 10
        digitBuf[pos] = int32(limbVal - quotient * 10)
        limbVal = quotient
      bufLen = limbDigits
    var stopped = false
    for revIdx in countdown(bufLen - 1, 0):
      let nextNode = nodes[current].children[digitBuf[revIdx]]
      if nextNode == 0 or nodes[nextNode].remaining == 0:
        stopped = true
        break
      current = nextNode
      walkPath[pathLen] = current
      pathLen += 1
      if nodes[current].firstMatch == unsolvedState:
        nodes[current].firstMatch = fibIndex
        answeredHere += 1
      if pathLen >= maxQueryDigits:
        stopped = true
        break
    if stopped:
      break
    limbIdx -= 1
  if answeredHere > 0:
    pendingQueries -= answeredHere
    var resolvedBelow = 0'i32
    for depthIdx in countdown(pathLen - 1, 0):
      let nodeIdx = walkPath[depthIdx]
      if nodes[nodeIdx].firstMatch == fibIndex:
        resolvedBelow += 1
      nodes[nodeIdx].remaining -= resolvedBelow

for fibIndex in 0..<maxFibIndex:
  if pendingQueries == 0:
    break
  if fibIndex > 0:
    var carry = 0'i64
    for limbIdx in 0..topLimb:
      var sum = prevFib[limbIdx] + currFib[limbIdx] + carry
      if sum >= limbBase:
        sum -= limbBase
        carry = 1
      else:
        carry = 0
      nextFib[limbIdx] = sum
    if carry != 0:
      if topLimb < limbCount - 1:
        topLimb += 1
        nextFib[topLimb] = carry
      else:
        for limbIdx in 0..<limbCount - 1:
          currFib[limbIdx] = currFib[limbIdx + 1]
          nextFib[limbIdx] = nextFib[limbIdx + 1]
        currFib[limbCount - 1] = 0
        nextFib[limbCount - 1] = carry
    for limbIdx in 0..topLimb:
      prevFib[limbIdx] = currFib[limbIdx]
      currFib[limbIdx] = nextFib[limbIdx]
  walkFibonacci(int32(fibIndex))

var outputBuffer = ""
var intBuf: array[16, char]

proc flushOutput() =
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc appendInt(value: int) =
  if value < 0:
    outputBuffer.add '-'
    outputBuffer.add '1'
    return
  if value == 0:
    outputBuffer.add '0'
    return
  var remaining = value
  var count = 0
  while remaining > 0:
    let quotient = remaining div 10
    intBuf[count] = chr(firstDigitCode + remaining - quotient * 10)
    remaining = quotient
    count += 1
  for revIdx in countdown(count - 1, 0):
    outputBuffer.add intBuf[revIdx]

for caseIdx in 0..<caseCount:
  outputBuffer.add "Case #"
  appendInt(caseIdx + 1)
  outputBuffer.add ": "
  let targetNode = queryNodes[caseIdx]
  if targetNode >= 0:
    appendInt(int(nodes[targetNode].firstMatch))
  else:
    appendInt(-1)
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    flushOutput()

flushOutput()
