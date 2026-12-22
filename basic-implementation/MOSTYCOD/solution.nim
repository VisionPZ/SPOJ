{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 18
const outputGuardBytes = 128
const readChunkBytes = 1 shl 16
const initialTapeCapacity = 16384
const maxEvaluations = 100
const firstDigitValue = 48
const lastDigitValue = 57
const minusCharValue = 45
const asteriskChar = '*'
const digitPairs = "00010203040506070809101112131415161718192021222324252627282930313233343536373839404142434445464748495051525354555657585960616263646566676869707172737475767778798081828384858687888990919293949596979899"

type
  TokenKind = enum
    tokMove
    tokAdd
    tokOpen
    tokClose
    tokPrint

  RawToken = object
    kind: TokenKind
    value: int32

  OpKind = enum
    opBlock
    opClear
    opMulAdd
    opScan
    opJumpZero
    opJumpNonZero
    opPrint

  DeltaEntry = object
    offset: int32
    amount: uint32

  Instruction = object
    kind: OpKind
    shift: int32
    maxReach: int32
    target: int32
    stepInv: uint32
    stepShift: int32
    stepMask: uint32
    deltaStart: int32
    deltaCount: int32

var outputBuffer: array[flushBlockBytes + outputGuardBytes, char]
var outputPos = 0

var tapeData: seq[uint32]
var deltaPool: seq[DeltaEntry]
var instructions: seq[Instruction]

proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr(outputBuffer[0]), outputPos)
    outputPos = 0

proc appendChar(character: char) =
  outputBuffer[outputPos] = character
  inc outputPos

proc appendArrow() =
  outputBuffer[outputPos] = ' '
  outputBuffer[outputPos + 1] = '-'
  outputBuffer[outputPos + 2] = '-'
  outputBuffer[outputPos + 3] = '>'
  outputBuffer[outputPos + 4] = ' '
  outputPos += 5

proc appendUint32(value: uint32) =
  var remaining = value
  var tempDigits: array[12, char]
  var digitCount = 0
  while remaining >= 100'u32:
    let pairIndex = int((remaining mod 100'u32) * 2'u32)
    remaining = remaining div 100'u32
    tempDigits[digitCount] = digitPairs[pairIndex + 1]
    tempDigits[digitCount + 1] = digitPairs[pairIndex]
    digitCount += 2
  if remaining >= 10'u32:
    let pairIndex = int(remaining * 2'u32)
    tempDigits[digitCount] = digitPairs[pairIndex + 1]
    tempDigits[digitCount + 1] = digitPairs[pairIndex]
    digitCount += 2
  else:
    tempDigits[digitCount] = char(int(remaining) + firstDigitValue)
    inc digitCount
  while digitCount > 0:
    dec digitCount
    outputBuffer[outputPos] = tempDigits[digitCount]
    inc outputPos

proc appendInt32(value: int32) =
  if value < 0'i32:
    outputBuffer[outputPos] = '-'
    inc outputPos
    appendUint32(0'u32 - cast[uint32](value))
  else:
    appendUint32(uint32(value))

proc readAllInput(): string =
  var inputData = newStringOfCap(readChunkBytes)
  var readChunk = newString(readChunkBytes)
  while true:
    let bytesRead = readBuffer(stdin, addr(readChunk[0]), readChunkBytes)
    if bytesRead <= 0:
      break
    let prevLength = inputData.len
    inputData.setLen(prevLength + bytesRead)
    copyMem(addr(inputData[prevLength]), addr(readChunk[0]), bytesRead)
  result = inputData

proc readNextInt32(inputData: string, scanPos: var int, parsedValue: var int32): bool =
  let inputLength = inputData.len
  while scanPos < inputLength and int(inputData[scanPos]) <= 32:
    inc scanPos
  if scanPos >= inputLength:
    return false
  var isNegative = false
  if int(inputData[scanPos]) == minusCharValue:
    isNegative = true
    inc scanPos
  var accumulator: uint32 = 0'u32
  while scanPos < inputLength:
    let byteValue = int(inputData[scanPos])
    if byteValue < firstDigitValue or byteValue > lastDigitValue:
      break
    accumulator = accumulator * 10'u32 + uint32(byteValue - firstDigitValue)
    inc scanPos
  if isNegative:
    parsedValue = cast[int32](0'u32 - accumulator)
  else:
    parsedValue = cast[int32](accumulator)
  result = true

proc readNextToken(inputData: string, scanPos: var int, parsedToken: var RawToken): bool =
  let inputLength = inputData.len
  while scanPos < inputLength and int(inputData[scanPos]) <= 32:
    inc scanPos
  if scanPos >= inputLength:
    return false
  let tokenStart = scanPos
  while scanPos < inputLength and int(inputData[scanPos]) > 32:
    inc scanPos
  let firstChar = inputData[tokenStart]
  if firstChar == 'D':
    if scanPos - tokenStart == 4:
      parsedToken = RawToken(kind: tokMove, value: 1'i32)
    else:
      parsedToken = RawToken(kind: tokAdd, value: -1'i32)
  elif firstChar == 'F':
    parsedToken = RawToken(kind: tokMove, value: -1'i32)
  elif firstChar == 'I':
    parsedToken = RawToken(kind: tokAdd, value: 1'i32)
  elif firstChar == 'C':
    parsedToken = RawToken(kind: tokOpen, value: 0'i32)
  elif firstChar == 'M':
    parsedToken = RawToken(kind: tokClose, value: 0'i32)
  else:
    parsedToken = RawToken(kind: tokPrint, value: 0'i32)
  result = true

proc modInverseOdd32(oddValue: uint32): uint32 =
  var invValue: uint32 = 1'u32
  for stepIndex in 0 .. 4:
    invValue = invValue * (2'u32 - oddValue * invValue)
  result = invValue

proc countTrailingZeros32(value: uint32): int32 =
  var remaining = value
  var zeroCount: int32 = 0
  while (remaining and 1'u32) == 0'u32:
    remaining = remaining shr 1
    inc zeroCount
  result = zeroCount

proc addDelta(blockDeltas: var seq[DeltaEntry], offset: int32, amount: uint32) =
  for entryIndex in 0 ..< blockDeltas.len:
    if blockDeltas[entryIndex].offset == offset:
      let updated = blockDeltas[entryIndex].amount + amount
      if updated == 0'u32:
        let lastIndex = blockDeltas.len - 1
        if entryIndex != lastIndex:
          blockDeltas[entryIndex] = blockDeltas[lastIndex]
        blockDeltas.setLen(lastIndex)
      else:
        blockDeltas[entryIndex].amount = updated
      return
  blockDeltas.add(DeltaEntry(offset: offset, amount: amount))

proc pushBlock(blockDeltas: seq[DeltaEntry], netShift, maxReach: int32) =
  if blockDeltas.len == 0 and netShift == 0 and maxReach == 0:
    return
  let deltaStart = int32(deltaPool.len)
  for entry in blockDeltas:
    deltaPool.add(entry)
  instructions.add(Instruction(
    kind: opBlock,
    shift: netShift,
    maxReach: maxReach,
    deltaStart: deltaStart,
    deltaCount: int32(blockDeltas.len)
  ))

proc tryFoldSimpleLoop(blockDeltas: seq[DeltaEntry], netShift, maxReach: int32): bool =
  if netShift != 0:
    if blockDeltas.len == 0:
      instructions.add(Instruction(
        kind: opScan,
        shift: netShift,
        maxReach: maxReach
      ))
      return true
    return false
  var stepDelta: uint32 = 0'u32
  var stepPos = -1
  for entryIndex in 0 ..< blockDeltas.len:
    if blockDeltas[entryIndex].offset == 0'i32:
      stepDelta = blockDeltas[entryIndex].amount
      stepPos = entryIndex
      break
  if stepPos < 0:
    return false
  let trailingZeros = countTrailingZeros32(stepDelta)
  let oddStep = stepDelta shr trailingZeros
  let invOdd = modInverseOdd32(oddStep)
  var stepMask: uint32 = 0'u32
  if trailingZeros > 0:
    stepMask = (1'u32 shl trailingZeros) - 1'u32
  if blockDeltas.len == 1 and trailingZeros == 0:
    instructions.add(Instruction(
      kind: opClear,
      maxReach: maxReach
    ))
    return true
  let deltaStart = int32(deltaPool.len)
  var keptCount: int32 = 0
  for entryIndex in 0 ..< blockDeltas.len:
    if entryIndex != stepPos:
      deltaPool.add(blockDeltas[entryIndex])
      inc keptCount
  instructions.add(Instruction(
    kind: opMulAdd,
    maxReach: maxReach,
    stepInv: invOdd,
    stepShift: trailingZeros,
    stepMask: stepMask,
    deltaStart: deltaStart,
    deltaCount: keptCount
  ))
  return true

proc compileProgram(tokens: seq[RawToken]) =
  var openStack: seq[int] = @[]
  var blockDeltas: seq[DeltaEntry] = @[]
  var curOffset: int32 = 0
  var maxReach: int32 = 0

  deltaPool = @[]
  instructions = @[]

  for token in tokens:
    if token.kind == tokMove:
      curOffset += token.value
      if curOffset > maxReach:
        maxReach = curOffset
    elif token.kind == tokAdd:
      addDelta(blockDeltas, curOffset, cast[uint32](token.value))
    elif token.kind == tokOpen:
      if blockDeltas.len > 0 or curOffset != 0 or maxReach != 0:
        pushBlock(blockDeltas, curOffset, maxReach)
        blockDeltas.setLen(0)
        curOffset = 0
        maxReach = 0
      openStack.add(instructions.len)
      instructions.add(Instruction(kind: opJumpZero))
    elif token.kind == tokClose:
      let openPos = openStack.pop()
      let isSimpleInner = openPos == instructions.len - 1
      if isSimpleInner and tryFoldSimpleLoop(blockDeltas, curOffset, maxReach):
        let folded = instructions.pop()
        instructions[openPos] = folded
        blockDeltas.setLen(0)
        curOffset = 0
        maxReach = 0
      else:
        if blockDeltas.len > 0 or curOffset != 0 or maxReach != 0:
          pushBlock(blockDeltas, curOffset, maxReach)
          blockDeltas.setLen(0)
          curOffset = 0
          maxReach = 0
        let closePos = instructions.len
        instructions[openPos].target = int32(closePos)
        instructions.add(Instruction(kind: opJumpNonZero, target: int32(openPos)))
    else:
      if blockDeltas.len > 0 or curOffset != 0 or maxReach != 0:
        pushBlock(blockDeltas, curOffset, maxReach)
        blockDeltas.setLen(0)
        curOffset = 0
        maxReach = 0
      instructions.add(Instruction(kind: opPrint))
  if blockDeltas.len > 0 or curOffset != 0 or maxReach != 0:
    pushBlock(blockDeltas, curOffset, maxReach)

proc ensureTapeCapacity(requiredIndex: int) =
  if requiredIndex < tapeData.len:
    return
  var newCapacity = tapeData.len
  while newCapacity <= requiredIndex:
    newCapacity = newCapacity shl 1
  tapeData.setLen(newCapacity)

proc writeEvaluation(pointerIndex, maxVisited: int, printedCount: int) =
  if printedCount > 0:
    appendChar('\n')
    if outputPos >= flushBlockBytes:
      flushOutput()
  for cellIndex in 0 .. maxVisited:
    if cellIndex == pointerIndex:
      appendChar(asteriskChar)
    appendUint32(uint32(cellIndex))
    appendArrow()
    appendInt32(cast[int32](tapeData[cellIndex]))
    appendChar('\n')
    if outputPos >= flushBlockBytes:
      flushOutput()

proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  var initialCount: int32 = 0
  var startPointer: int32 = 0
  var actionCount: int32 = 0
  var evalHint: int32 = 0
  if not readNextInt32(inputData, scanPos, initialCount):
    return
  discard readNextInt32(inputData, scanPos, startPointer)
  discard readNextInt32(inputData, scanPos, actionCount)
  discard readNextInt32(inputData, scanPos, evalHint)

  var tapeCap = initialTapeCapacity
  while tapeCap <= int(initialCount):
    tapeCap = tapeCap shl 1
  tapeData = newSeq[uint32](tapeCap)
  for cellIndex in 0 ..< int(initialCount):
    var cellValue: int32 = 0
    discard readNextInt32(inputData, scanPos, cellValue)
    tapeData[cellIndex] = cast[uint32](cellValue)

  var tokens: seq[RawToken] = newSeqOfCap[RawToken](int(actionCount))
  for actionIndex in 0 ..< int(actionCount):
    var parsedToken: RawToken
    if not readNextToken(inputData, scanPos, parsedToken):
      break
    tokens.add(parsedToken)

  compileProgram(tokens)

  var pointerIndex = int(startPointer)
  var maxVisited = int(initialCount) - 1
  var printedCount = 0
  let instCount = instructions.len
  var instIndex = 0

  while instIndex < instCount:
    let inst = instructions[instIndex]
    case inst.kind
    of opBlock:
      let reachIndex = pointerIndex + int(inst.maxReach)
      if reachIndex > maxVisited:
        maxVisited = reachIndex
        ensureTapeCapacity(maxVisited)
      let deltaEnd = int(inst.deltaStart + inst.deltaCount)
      var dIdx = int(inst.deltaStart)
      while dIdx < deltaEnd:
        let entry = deltaPool[dIdx]
        let cellPos = pointerIndex + int(entry.offset)
        tapeData[cellPos] = tapeData[cellPos] + entry.amount
        inc dIdx
      pointerIndex += int(inst.shift)
    of opClear:
      if tapeData[pointerIndex] != 0'u32:
        let reachIndex = pointerIndex + int(inst.maxReach)
        if reachIndex > maxVisited:
          maxVisited = reachIndex
          ensureTapeCapacity(maxVisited)
        tapeData[pointerIndex] = 0'u32
    of opMulAdd:
      let cellVal = tapeData[pointerIndex]
      if cellVal != 0'u32:
        if inst.stepShift == 0'i32 or (cellVal and inst.stepMask) == 0'u32:
          var iterCount: uint32
          if inst.stepShift == 0'i32:
            iterCount = (0'u32 - cellVal) * inst.stepInv
          else:
            let highMask = (not 0'u32) shr inst.stepShift
            iterCount = (((0'u32 - cellVal) shr inst.stepShift) * inst.stepInv) and highMask
          let reachIndex = pointerIndex + int(inst.maxReach)
          if reachIndex > maxVisited:
            maxVisited = reachIndex
            ensureTapeCapacity(maxVisited)
          let deltaEnd = int(inst.deltaStart + inst.deltaCount)
          var dIdx = int(inst.deltaStart)
          while dIdx < deltaEnd:
            let entry = deltaPool[dIdx]
            let cellPos = pointerIndex + int(entry.offset)
            tapeData[cellPos] = tapeData[cellPos] + entry.amount * iterCount
            inc dIdx
          tapeData[pointerIndex] = 0'u32
        else:
          while true:
            discard
    of opScan:
      while tapeData[pointerIndex] != 0'u32:
        let reachIndex = pointerIndex + int(inst.maxReach)
        if reachIndex > maxVisited:
          maxVisited = reachIndex
          ensureTapeCapacity(maxVisited)
        pointerIndex += int(inst.shift)
    of opJumpZero:
      if tapeData[pointerIndex] == 0'u32:
        instIndex = int(inst.target)
    of opJumpNonZero:
      if tapeData[pointerIndex] != 0'u32:
        instIndex = int(inst.target)
    of opPrint:
      writeEvaluation(pointerIndex, maxVisited, printedCount)
      inc printedCount
      if printedCount >= maxEvaluations:
        break
    inc instIndex

  flushOutput()

main()
