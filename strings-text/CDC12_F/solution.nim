{.push checks: off.}
{.passC: "-O3".}

const
  InputBufSize = 1 shl 18
  OutputBufSize = 1 shl 18
  OutputFlushMargin = 32
  MaxStates = 128
  MaxChars = 256
  ByteChunks = 16
  MaxTransSlots = MaxChars * MaxStates
  MaxChunkTables = MaxChars * ByteChunks

type
  Mask128 = object
    lo: uint64
    hi: uint64

var
  inputBuf: array[InputBufSize, char]
  inputPos: int
  inputLen: int
  outputBuf: array[OutputBufSize, char]
  outputPos: int
  charEpoch: array[MaxChars, uint32]
  charByteMask: array[MaxChars, uint16]
  transEpoch: array[MaxTransSlots, uint32]
  transLo: array[MaxTransSlots, uint64]
  transHi: array[MaxTransSlots, uint64]
  chunkEpoch: array[MaxChunkTables, uint32]
  chunkTab: array[MaxChunkTables, array[256, Mask128]]
  curEpoch: uint32

proc refillInput(): bool =
  inputPos = 0
  inputLen = readBuffer(stdin, addr inputBuf[0], InputBufSize)
  result = inputLen > 0

proc readNextNonSpace(outCh: var char): bool =
  while true:
    if inputPos >= inputLen:
      if not refillInput():
        return false
    let ch = inputBuf[inputPos]
    inc inputPos
    if ord(ch) > 32:
      outCh = ch
      return true

proc readNextInt(parsed: var int): bool =
  var ch = '\0'
  if not readNextNonSpace(ch):
    return false
  var sign = 1
  if ch == '-':
    sign = -1
    if inputPos >= inputLen:
      if not refillInput():
        return false
    ch = inputBuf[inputPos]
    inc inputPos
  elif ch == '+':
    if inputPos >= inputLen:
      if not refillInput():
        return false
    ch = inputBuf[inputPos]
    inc inputPos
  var acc = 0
  while ch >= '0' and ch <= '9':
    acc = acc * 10 + (ord(ch) - ord('0'))
    if inputPos >= inputLen:
      if not refillInput():
        break
    ch = inputBuf[inputPos]
    inc inputPos
  parsed = sign * acc
  result = true

proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0

proc writeScenarioHeader(caseIdx: int) =
  if outputPos + OutputFlushMargin >= OutputBufSize:
    flushOutput()
  const hdr = "Scenario #"
  for idx in 0 ..< hdr.len:
    outputBuf[outputPos] = hdr[idx]
    inc outputPos
  var digits: array[12, char]
  var count = 0
  var cur = caseIdx
  while cur > 0:
    let q = cur div 10
    digits[count] = char(ord('0') + (cur - q * 10))
    inc count
    cur = q
  while count > 0:
    dec count
    outputBuf[outputPos] = digits[count]
    inc outputPos
  outputBuf[outputPos] = ':'
  inc outputPos
  outputBuf[outputPos] = '\n'
  inc outputPos

proc writeAccepted() =
  const msg = " Accepted\n"
  for idx in 0 ..< msg.len:
    outputBuf[outputPos] = msg[idx]
    inc outputPos

proc writeRejected() =
  const msg = " Rejected\n"
  for idx in 0 ..< msg.len:
    outputBuf[outputPos] = msg[idx]
    inc outputPos

proc buildChunk(ch: int; bi: int; cKey: int) =
  chunkEpoch[cKey] = curEpoch
  var baseLo: array[8, uint64]
  var baseHi: array[8, uint64]
  let baseState = bi shl 3
  let charShift = ch shl 7
  for bit in 0 .. 7:
    let tIdx = charShift or (baseState or bit)
    if transEpoch[tIdx] == curEpoch:
      baseLo[bit] = transLo[tIdx]
      baseHi[bit] = transHi[tIdx]
    else:
      baseLo[bit] = 0'u64
      baseHi[bit] = 0'u64
  chunkTab[cKey][0].lo = 0'u64
  chunkTab[cKey][0].hi = 0'u64
  for bit in 0 .. 7:
    let bLo = baseLo[bit]
    let bHi = baseHi[bit]
    let half = 1 shl bit
    for m in 0 ..< half:
      let dst = half + m
      chunkTab[cKey][dst].lo = chunkTab[cKey][m].lo or bLo
      chunkTab[cKey][dst].hi = chunkTab[cKey][m].hi or bHi

proc solveCase(caseIdx: int) =
  var numStates = 0
  var numTrans = 0
  var numFinals = 0
  var initState = 0
  if not readNextInt(numStates):
    return
  if not readNextInt(numTrans):
    return
  if not readNextInt(numFinals):
    return
  if not readNextInt(initState):
    return

  curEpoch = curEpoch + 1'u32
  var finalLo = 0'u64
  var finalHi = 0'u64
  for idx in 0 ..< numFinals:
    var fState = 0
    if not readNextInt(fState):
      break
    if fState >= 0 and fState < 64:
      finalLo = finalLo or (1'u64 shl fState)
    elif fState >= 64 and fState < MaxStates:
      finalHi = finalHi or (1'u64 shl (fState - 64))

  for idx in 0 ..< numTrans:
    var srcState = 0
    var dstState = 0
    var trChar = '\0'
    if not readNextInt(srcState):
      break
    if not readNextInt(dstState):
      break
    if not readNextNonSpace(trChar):
      break
    if srcState >= 0 and srcState < MaxStates and dstState >= 0 and dstState < MaxStates:
      let c = ord(trChar)
      if charEpoch[c] != curEpoch:
        charEpoch[c] = curEpoch
        charByteMask[c] = 0'u16
      charByteMask[c] = charByteMask[c] or (1'u16 shl (srcState shr 3))
      let tIdx = (c shl 7) or srcState
      if transEpoch[tIdx] != curEpoch:
        transEpoch[tIdx] = curEpoch
        transLo[tIdx] = 0'u64
        transHi[tIdx] = 0'u64
      if dstState < 64:
        transLo[tIdx] = transLo[tIdx] or (1'u64 shl dstState)
      else:
        transHi[tIdx] = transHi[tIdx] or (1'u64 shl (dstState - 64))

  var numStrings = 0
  if not readNextInt(numStrings):
    return

  var startLo = 0'u64
  var startHi = 0'u64
  if initState >= 0 and initState < 64:
    startLo = 1'u64 shl initState
  elif initState >= 64 and initState < MaxStates:
    startHi = 1'u64 shl (initState - 64)

  let hasFinals = (finalLo != 0'u64) or (finalHi != 0'u64)
  let hasStart = (startLo != 0'u64) or (startHi != 0'u64)

  writeScenarioHeader(caseIdx)

  for sIdx in 0 ..< numStrings:
    var ch = '\0'
    if not readNextNonSpace(ch):
      break
    var curLo = startLo
    var curHi = startHi
    var alive = hasFinals and hasStart
    while ord(ch) > 32:
      if outputPos + OutputFlushMargin >= OutputBufSize:
        flushOutput()
      outputBuf[outputPos] = ch
      inc outputPos
      if alive:
        let c = ord(ch)
        if charEpoch[c] != curEpoch:
          alive = false
        else:
          let bmask = charByteMask[c]
          var nextLo = 0'u64
          var nextHi = 0'u64
          if (bmask and 0x00FF'u16) != 0'u16:
            var w = curLo
            var bi = 0
            while w != 0'u64:
              let b = int(w and 0xFF'u64)
              if b != 0 and ((bmask and (1'u16 shl bi)) != 0'u16):
                let cKey = (c shl 4) or bi
                if chunkEpoch[cKey] != curEpoch:
                  buildChunk(c, bi, cKey)
                let entry = chunkTab[cKey][b]
                nextLo = nextLo or entry.lo
                nextHi = nextHi or entry.hi
              w = w shr 8
              inc bi
          if (bmask and 0xFF00'u16) != 0'u16:
            var w = curHi
            var bi = 8
            while w != 0'u64:
              let b = int(w and 0xFF'u64)
              if b != 0 and ((bmask and (1'u16 shl bi)) != 0'u16):
                let cKey = (c shl 4) or bi
                if chunkEpoch[cKey] != curEpoch:
                  buildChunk(c, bi, cKey)
                let entry = chunkTab[cKey][b]
                nextLo = nextLo or entry.lo
                nextHi = nextHi or entry.hi
              w = w shr 8
              inc bi
          curLo = nextLo
          curHi = nextHi
          if curLo == 0'u64 and curHi == 0'u64:
            alive = false
      if inputPos >= inputLen:
        if not refillInput():
          break
      ch = inputBuf[inputPos]
      inc inputPos
    if alive and (((curLo and finalLo) != 0'u64) or ((curHi and finalHi) != 0'u64)):
      writeAccepted()
    else:
      writeRejected()

proc solveAll() =
  var testCount = 0
  if not readNextInt(testCount):
    return
  for caseIdx in 1 .. testCount:
    solveCase(caseIdx)
  flushOutput()

solveAll()
