{.push checks: off.}
{.passC: "-O3".}

const
  readChunkBytes = 1 shl 18
  flushThreshold = 1 shl 18
  maxSingleCaseBytes = 16384
  outCap = flushThreshold + maxSingleCaseBytes
  maxNodes = 80
  maxRows = 160
  firstDigitCode = 48
  lastDigitCode = 57

proc readAllInput(): string =
  var inputData = newString(0)
  var chunkBuffer = newString(readChunkBytes)
  while true:
    let bytesRead = stdin.readBuffer(addr chunkBuffer[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let previousLen = inputData.len
    inputData.setLen(previousLen + bytesRead)
    copyMem(addr inputData[previousLen], addr chunkBuffer[0], bytesRead)
  result = inputData

proc nextInt(inputData: string, scanPos: var int, hasValue: var bool): int =
  let totalLen = inputData.len
  while scanPos < totalLen and (ord(inputData[scanPos]) < firstDigitCode or ord(inputData[scanPos]) > lastDigitCode):
    inc scanPos
  if scanPos >= totalLen:
    hasValue = false
    return 0
  var value = 0
  while scanPos < totalLen and ord(inputData[scanPos]) >= firstDigitCode and ord(inputData[scanPos]) <= lastDigitCode:
    value = value * 10 + (ord(inputData[scanPos]) - firstDigitCode)
    inc scanPos
  hasValue = true
  result = value

proc flushOutput(outBuffer: var seq[char], outLen: var int) =
  if outLen > 0:
    discard stdout.writeBuffer(addr outBuffer[0], outLen)
    outLen = 0

proc appendCaseHeader(outBuffer: var seq[char], outLen: var int, caseNumber: int) =
  outBuffer[outLen] = 'C'
  outBuffer[outLen + 1] = 'a'
  outBuffer[outLen + 2] = 's'
  outBuffer[outLen + 3] = 'e'
  outBuffer[outLen + 4] = ' '
  outBuffer[outLen + 5] = '#'
  outLen = outLen + 6
  var digits: array[16, char]
  var digitCount = 0
  var remaining = caseNumber
  while remaining > 0:
    let quotient = remaining div 10
    digits[digitCount] = chr(firstDigitCode + (remaining - quotient * 10))
    inc digitCount
    remaining = quotient
  while digitCount > 0:
    dec digitCount
    outBuffer[outLen] = digits[digitCount]
    inc outLen
  outBuffer[outLen] = ':'
  outBuffer[outLen + 1] = '\n'
  outLen = outLen + 2

proc solve() =
  let inputData = readAllInput()
  var scanPos = 0
  var hasValue = false
  let testCount = nextInt(inputData, scanPos, hasValue)
  if not hasValue or testCount <= 0:
    return

  var outBuffer = newSeq[char](outCap)
  var outLen = 0

  var perm: array[maxNodes, int]
  var insertPos: array[maxNodes + 2, int]
  var prevKey: array[maxNodes + 2, int]
  var nextKey: array[maxNodes + 2, int]
  var parentKey: array[maxNodes + 1, int]
  var leftChild: array[maxNodes + 1, int]
  var rightChild: array[maxNodes + 1, int]
  var depth: array[maxNodes + 1, int]
  var rowLen: array[maxRows, int]
  var rowStart: array[maxRows, int]

  for caseNumber in 1 .. testCount:
    let nodeCount = nextInt(inputData, scanPos, hasValue)
    if not hasValue or nodeCount <= 0:
      break

    for idx in 0 ..< nodeCount:
      let key = nextInt(inputData, scanPos, hasValue)
      perm[idx] = key
      insertPos[key] = idx + 1

    insertPos[0] = 0
    insertPos[nodeCount + 1] = 0

    for key in 0 .. (nodeCount + 1):
      prevKey[key] = key - 1
      nextKey[key] = key + 1

    for key in 1 .. nodeCount:
      leftChild[key] = 0
      rightChild[key] = 0

    var idx = nodeCount - 1
    while idx >= 1:
      let key = perm[idx]
      let pred = prevKey[key]
      let succ = nextKey[key]
      nextKey[pred] = succ
      prevKey[succ] = pred
      if insertPos[pred] > insertPos[succ]:
        parentKey[key] = pred
        rightChild[pred] = key
      else:
        parentKey[key] = succ
        leftChild[succ] = key
      dec idx

    depth[perm[0]] = 0
    var maxDepth = 0
    for forwardIdx in 1 ..< nodeCount:
      let key = perm[forwardIdx]
      let nodeDepth = depth[parentKey[key]] + 1
      depth[key] = nodeDepth
      if nodeDepth > maxDepth:
        maxDepth = nodeDepth

    let maxRow = maxDepth * 2
    for row in 0 .. maxRow:
      rowLen[row] = 0

    for key in 1 .. nodeCount:
      let row = depth[key] * 2
      let rc = rightChild[key]
      let lc = leftChild[key]
      let rightEdge = if rc != 0: rc else: key
      if rightEdge > rowLen[row]:
        rowLen[row] = rightEdge
      if lc != 0 and lc > rowLen[row + 1]:
        rowLen[row + 1] = lc
      if rc != 0 and rc > rowLen[row + 1]:
        rowLen[row + 1] = rc

    if outLen >= flushThreshold:
      flushOutput(outBuffer, outLen)

    appendCaseHeader(outBuffer, outLen, caseNumber)

    for row in 0 .. maxRow:
      rowStart[row] = outLen
      let width = rowLen[row]
      for col in 0 ..< width:
        outBuffer[outLen + col] = ' '
      outBuffer[outLen + width] = '\n'
      outLen = outLen + width + 1

    for key in 1 .. nodeCount:
      let row = depth[key] * 2
      let base = rowStart[row]
      let col = key - 1
      outBuffer[base + col] = 'o'
      let lc = leftChild[key]
      if lc != 0:
        let leftCol = lc - 1
        outBuffer[base + leftCol] = '+'
        for mid in (leftCol + 1) ..< col:
          outBuffer[base + mid] = '-'
        outBuffer[rowStart[row + 1] + leftCol] = '|'
      let rc = rightChild[key]
      if rc != 0:
        let rightCol = rc - 1
        outBuffer[base + rightCol] = '+'
        for mid in (col + 1) ..< rightCol:
          outBuffer[base + mid] = '-'
        outBuffer[rowStart[row + 1] + rightCol] = '|'

  flushOutput(outBuffer, outLen)

solve()
