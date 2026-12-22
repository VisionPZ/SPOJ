{.push checks: off.}
{.passC: "-O3".}

const
  readChunkBytes = 1 shl 20
  flushBlockBytes = 1 shl 18
  maxNodes = 256
  wordCount = 4
  tableSize = 512
  tableMask = tableSize - 1
  verbFlag = 1'u64 shl 63
  alphabetBase = 53'u64
  firstDigitValue = 48
  maxTokensPerLine = 6
  upperOffset = 1
  lowerOffset = 27

type
  BitRow = array[wordCount, uint64]

proc countTrailingZeros(value: uint64): cint {.importc: "__builtin_ctzll", nodecl.}

var
  inputData: string
  inputLength: int
  scanPos: int
  outputBuffer: string
  answersBuffer: string
  tableKeys: array[tableSize, uint64]
  tableIds: array[tableSize, int32]
  tableGen: array[tableSize, int32]
  currentGen: int32
  nodeCount: int
  reach: array[maxNodes, BitRow]
  revReach: array[maxNodes, BitRow]
  tokenKeys: array[maxTokensPerLine, uint64]

proc readAllInput() =
  inputData = newString(readChunkBytes)
  var totalRead = 0
  while true:
    if totalRead + readChunkBytes > inputData.len:
      inputData.setLen(inputData.len * 2)
    let gotBytes = stdin.readBuffer(addr inputData[totalRead], readChunkBytes)
    if gotBytes <= 0:
      break
    totalRead += gotBytes
  inputLength = totalRead

proc mixHash(key: uint64): int {.inline.} =
  var mixed = key + 0x9e3779b97f4a7c15'u64
  mixed = (mixed xor (mixed shr 30)) * 0xbf58476d1ce4e5b9'u64
  mixed = (mixed xor (mixed shr 27)) * 0x94d049bb133111eb'u64
  mixed = mixed xor (mixed shr 31)
  int(mixed and uint64(tableMask))

proc encodeSlice(startIdx, endIdx: int): uint64 {.inline.} =
  var code = 0'u64
  var pos = startIdx
  while pos < endIdx:
    let ch = inputData[pos]
    var digit = 0'u64
    if ch >= 'A' and ch <= 'Z':
      digit = uint64(int(ch) - int('A') + upperOffset)
    elif ch >= 'a' and ch <= 'z':
      digit = uint64(int(ch) - int('a') + lowerOffset)
    code = code * alphabetBase + digit
    pos += 1
  code

proc encodeLiteral(word: string): uint64 =
  var code = 0'u64
  for ch in word:
    if ch >= 'A' and ch <= 'Z':
      code = code * alphabetBase + uint64(int(ch) - int('A') + upperOffset)
    elif ch >= 'a' and ch <= 'z':
      code = code * alphabetBase + uint64(int(ch) - int('a') + lowerOffset)
  code

proc findNode(key: uint64): int {.inline.} =
  var slot = mixHash(key)
  while tableGen[slot] == currentGen:
    if tableKeys[slot] == key:
      return int(tableIds[slot])
    slot = (slot + 1) and tableMask
  -1

proc getOrAddNode(key: uint64): int {.inline.} =
  var slot = mixHash(key)
  while tableGen[slot] == currentGen:
    if tableKeys[slot] == key:
      return int(tableIds[slot])
    slot = (slot + 1) and tableMask
  let newId = nodeCount
  nodeCount += 1
  tableGen[slot] = currentGen
  tableKeys[slot] = key
  tableIds[slot] = int32(newId)
  var wordIdx = 0
  while wordIdx < wordCount:
    reach[newId][wordIdx] = 0'u64
    revReach[newId][wordIdx] = 0'u64
    wordIdx += 1
  let selfWord = newId shr 6
  let selfBit = 1'u64 shl (newId and 63)
  reach[newId][selfWord] = selfBit
  revReach[newId][selfWord] = selfBit
  newId

proc addImplication(fromKey, toKey: uint64) =
  let fromNode = getOrAddNode(fromKey)
  let toNode = getOrAddNode(toKey)
  let toWord = toNode shr 6
  let toBit = 1'u64 shl (toNode and 63)
  if (reach[fromNode][toWord] and toBit) != 0'u64:
    return
  var addedSources: BitRow
  var addedTargets: BitRow
  var wordIdx = 0
  while wordIdx < wordCount:
    addedSources[wordIdx] = revReach[fromNode][wordIdx] and (not revReach[toNode][wordIdx])
    addedTargets[wordIdx] = reach[toNode][wordIdx] and (not reach[fromNode][wordIdx])
    wordIdx += 1
  let target0 = addedTargets[0]
  let target1 = addedTargets[1]
  let target2 = addedTargets[2]
  let target3 = addedTargets[3]
  wordIdx = 0
  while wordIdx < wordCount:
    var mask = addedSources[wordIdx]
    let baseId = wordIdx shl 6
    while mask != 0'u64:
      let bitOffset = int(countTrailingZeros(mask))
      let srcNode = baseId + bitOffset
      reach[srcNode][0] = reach[srcNode][0] or target0
      reach[srcNode][1] = reach[srcNode][1] or target1
      reach[srcNode][2] = reach[srcNode][2] or target2
      reach[srcNode][3] = reach[srcNode][3] or target3
      mask = mask and (mask - 1'u64)
    wordIdx += 1
  let source0 = addedSources[0]
  let source1 = addedSources[1]
  let source2 = addedSources[2]
  let source3 = addedSources[3]
  wordIdx = 0
  while wordIdx < wordCount:
    var mask = addedTargets[wordIdx]
    let baseId = wordIdx shl 6
    while mask != 0'u64:
      let bitOffset = int(countTrailingZeros(mask))
      let dstNode = baseId + bitOffset
      revReach[dstNode][0] = revReach[dstNode][0] or source0
      revReach[dstNode][1] = revReach[dstNode][1] or source1
      revReach[dstNode][2] = revReach[dstNode][2] or source2
      revReach[dstNode][3] = revReach[dstNode][3] or source3
      mask = mask and (mask - 1'u64)
    wordIdx += 1

proc checkImplication(fromKey, toKey: uint64): char {.inline.} =
  if fromKey == toKey:
    return 'Y'
  let fromNode = findNode(fromKey)
  if fromNode < 0:
    return 'M'
  let toNode = findNode(toKey)
  if toNode < 0:
    return 'M'
  if (reach[fromNode][toNode shr 6] and (1'u64 shl (toNode and 63))) != 0'u64:
    return 'Y'
  'M'

proc nextCaseCount(): int =
  while scanPos < inputLength and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    scanPos += 1
  var value = 0
  while scanPos < inputLength and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + (int(inputData[scanPos]) - firstDigitValue)
    scanPos += 1
  while scanPos < inputLength and inputData[scanPos] != '\n':
    scanPos += 1
  if scanPos < inputLength:
    scanPos += 1
  value

proc flushOutput() {.inline.} =
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc solve() =
  readAllInput()
  let keyAre = encodeLiteral("are")
  let keyCan = encodeLiteral("can")
  let totalCases = nextCaseCount()
  outputBuffer = newStringOfCap(flushBlockBytes + 2048)
  answersBuffer = newStringOfCap(1024)
  var caseNumber = 1
  while caseNumber <= totalCases:
    currentGen += 1
    nodeCount = 0
    answersBuffer.setLen 0
    while scanPos < inputLength:
      let lineStart = scanPos
      var lineEnd = scanPos
      while lineEnd < inputLength and inputData[lineEnd] != '\n':
        lineEnd += 1
      if lineEnd < inputLength:
        scanPos = lineEnd + 1
      else:
        scanPos = lineEnd
      var trimmedEnd = lineEnd
      while trimmedEnd > lineStart and (inputData[trimmedEnd - 1] == '\r' or inputData[trimmedEnd - 1] == ' ' or inputData[trimmedEnd - 1] == '\t'):
        trimmedEnd -= 1
      var trimmedStart = lineStart
      while trimmedStart < trimmedEnd and (inputData[trimmedStart] == ' ' or inputData[trimmedStart] == '\t'):
        trimmedStart += 1
      if trimmedStart >= trimmedEnd:
        continue
      let endChar = inputData[trimmedEnd - 1]
      if endChar == '!':
        break
      var contentEnd = trimmedEnd - 1
      while contentEnd > trimmedStart and (inputData[contentEnd - 1] == ' ' or inputData[contentEnd - 1] == '\t'):
        contentEnd -= 1
      var tokenCount = 0
      var cursor = trimmedStart
      while cursor < contentEnd and tokenCount < maxTokensPerLine:
        while cursor < contentEnd and (inputData[cursor] == ' ' or inputData[cursor] == '\t'):
          cursor += 1
        let wordStart = cursor
        while cursor < contentEnd and inputData[cursor] != ' ' and inputData[cursor] != '\t':
          cursor += 1
        if cursor > wordStart:
          tokenKeys[tokenCount] = encodeSlice(wordStart, cursor)
          tokenCount += 1
      if endChar == '.':
        if tokenCount == 3:
          if tokenKeys[1] == keyAre:
            addImplication(tokenKeys[0], tokenKeys[2])
          else:
            addImplication(tokenKeys[0], tokenKeys[2] or verbFlag)
        elif tokenCount == 6:
          if tokenKeys[4] == keyCan:
            addImplication(tokenKeys[3] or verbFlag, tokenKeys[5] or verbFlag)
          else:
            addImplication(tokenKeys[3] or verbFlag, tokenKeys[5])
      elif endChar == '?':
        if tokenCount == 3:
          if tokenKeys[0] == keyAre:
            answersBuffer.add checkImplication(tokenKeys[1], tokenKeys[2])
          else:
            answersBuffer.add checkImplication(tokenKeys[1], tokenKeys[2] or verbFlag)
        elif tokenCount == 6:
          if tokenKeys[0] == keyCan:
            answersBuffer.add checkImplication(tokenKeys[4] or verbFlag, tokenKeys[5] or verbFlag)
          else:
            answersBuffer.add checkImplication(tokenKeys[4] or verbFlag, tokenKeys[5])
    outputBuffer.add "Case #"
    outputBuffer.add $caseNumber
    outputBuffer.add ":\n"
    outputBuffer.add answersBuffer
    outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      flushOutput()
    caseNumber += 1
  flushOutput()

solve()
