{.push checks: off.}
{.passC: "-O3".}

const
  inputBufSize = 1 shl 20
  outputBufSize = 1 shl 18
  outputGuardBytes = 8
  firstDigitCode = 48
  lastDigitCode = 57
  byteMask = 0xff
  zeroLineWord = 0x0a52455a59'u64
  evenLineWord = 0x0a504e4f59'u64
  oddLineWord = 0x0a4e544c504e4f4e'u64
  shortLineLen = 5
  longLineLen = 8
  laneWidth = 16

when defined(amd64) and (cpuEndian == littleEndian):
  type
    ByteVec16 {.importc: "__m128i", header: "<emmintrin.h>", bycopy.} = object

  proc loadVec16(source: pointer): ByteVec16 {.importc: "_mm_loadu_si128", header: "<emmintrin.h>".}
  proc fillVec16(value: cint): ByteVec16 {.importc: "_mm_set1_epi8", header: "<emmintrin.h>".}
  proc minVec16(leftVec, rightVec: ByteVec16): ByteVec16 {.importc: "_mm_min_epu8", header: "<emmintrin.h>".}
  proc maxVec16(leftVec, rightVec: ByteVec16): ByteVec16 {.importc: "_mm_max_epu8", header: "<emmintrin.h>".}
  proc lessSignedVec16(leftVec, rightVec: ByteVec16): ByteVec16 {.importc: "_mm_cmplt_epi8", header: "<emmintrin.h>".}
  proc greaterSignedVec16(leftVec, rightVec: ByteVec16): ByteVec16 {.importc: "_mm_cmpgt_epi8", header: "<emmintrin.h>".}
  proc orVec16(leftVec, rightVec: ByteVec16): ByteVec16 {.importc: "_mm_or_si128", header: "<emmintrin.h>".}
  proc highBitMask16(vec: ByteVec16): cint {.importc: "_mm_movemask_epi8", header: "<emmintrin.h>".}
  proc shiftRightVec16(vec: ByteVec16; bytes: cint): ByteVec16 {.importc: "_mm_srli_si128", header: "<emmintrin.h>".}
  proc lowInt32(vec: ByteVec16): cint {.importc: "_mm_cvtsi128_si32", header: "<emmintrin.h>".}
  proc trailingZeros(mask: cuint): cint {.importc: "__builtin_ctz", nodecl.}

  proc reduceMinByte(vec: ByteVec16): int {.inline.} =
    var folded = minVec16(vec, shiftRightVec16(vec, 8))
    folded = minVec16(folded, shiftRightVec16(folded, 4))
    folded = minVec16(folded, shiftRightVec16(folded, 2))
    folded = minVec16(folded, shiftRightVec16(folded, 1))
    result = int(lowInt32(folded) and byteMask)

  proc reduceMaxByte(vec: ByteVec16): int {.inline.} =
    var folded = maxVec16(vec, shiftRightVec16(vec, 8))
    folded = maxVec16(folded, shiftRightVec16(folded, 4))
    folded = maxVec16(folded, shiftRightVec16(folded, 2))
    folded = maxVec16(folded, shiftRightVec16(folded, 1))
    result = int(lowInt32(folded) and byteMask)

var
  inputBuf: array[inputBufSize, char]
  inputPos: int
  inputLen: int
  outputBuf: array[outputBufSize + outputGuardBytes, char]
  outputPos: int

proc refillInput(): bool {.inline.} =
  inputPos = 0
  inputLen = readBuffer(stdin, addr inputBuf[0], inputBufSize)
  result = inputLen > 0

proc flushOutput() {.inline.} =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0

proc readNextInt(): int {.inline.} =
  var ch = '\0'
  while true:
    if inputPos >= inputLen:
      if not refillInput():
        return 0
    ch = inputBuf[inputPos]
    inc inputPos
    if ch > ' ':
      break
  var value = 0
  while ch >= '0' and ch <= '9':
    value = value * 10 + (ord(ch) - firstDigitCode)
    if inputPos >= inputLen:
      if not refillInput():
        break
    ch = inputBuf[inputPos]
    inc inputPos
  result = value

proc emitAnswer(minDigit: int; maxDigit: int) {.inline.} =
  if outputPos >= outputBufSize:
    flushOutput()
  when cpuEndian == littleEndian:
    var packed: uint64
    var lineLen: int
    if minDigit == maxDigit:
      packed = zeroLineWord
      lineLen = shortLineLen
    elif ((maxDigit - minDigit) and 1) == 0:
      packed = evenLineWord
      lineLen = shortLineLen
    else:
      packed = oddLineWord
      lineLen = longLineLen
    copyMem(addr outputBuf[outputPos], addr packed, outputGuardBytes)
    outputPos += lineLen
  else:
    if minDigit == maxDigit:
      outputBuf[outputPos] = 'Y'
      outputBuf[outputPos + 1] = 'Z'
      outputBuf[outputPos + 2] = 'E'
      outputBuf[outputPos + 3] = 'R'
      outputBuf[outputPos + 4] = '\n'
      outputPos += shortLineLen
    elif ((maxDigit - minDigit) and 1) == 0:
      outputBuf[outputPos] = 'Y'
      outputBuf[outputPos + 1] = 'O'
      outputBuf[outputPos + 2] = 'N'
      outputBuf[outputPos + 3] = 'P'
      outputBuf[outputPos + 4] = '\n'
      outputPos += shortLineLen
    else:
      outputBuf[outputPos] = 'N'
      outputBuf[outputPos + 1] = 'O'
      outputBuf[outputPos + 2] = 'N'
      outputBuf[outputPos + 3] = 'P'
      outputBuf[outputPos + 4] = 'L'
      outputBuf[outputPos + 5] = 'T'
      outputBuf[outputPos + 6] = 'N'
      outputBuf[outputPos + 7] = '\n'
      outputPos += longLineLen

proc classifyNextNumber() {.inline.} =
  var ch = '\0'
  while true:
    if inputPos >= inputLen:
      if not refillInput():
        emitAnswer(0, 0)
        return
    ch = inputBuf[inputPos]
    inc inputPos
    if ch > ' ':
      break
  while ch == '0':
    if inputPos >= inputLen:
      if not refillInput():
        emitAnswer(0, 0)
        return
    ch = inputBuf[inputPos]
    inc inputPos
  if ch < '0' or ch > '9':
    emitAnswer(0, 0)
    return
  let firstCode = ord(ch)
  var minDigit = firstCode
  var maxDigit = firstCode
  when defined(amd64) and (cpuEndian == littleEndian):
    let zeroVec = fillVec16(cint(firstDigitCode))
    let nineVec = fillVec16(cint(lastDigitCode))
    var minVec = fillVec16(cint(firstCode))
    var maxVec = minVec
    let safeEnd = inputLen - laneWidth
    var scanPos = inputPos
    var finished = false
    while scanPos <= safeEnd:
      let chunk = loadVec16(addr inputBuf[scanPos])
      let nonDigitBits = highBitMask16(orVec16(lessSignedVec16(chunk, zeroVec), greaterSignedVec16(chunk, nineVec)))
      if nonDigitBits == 0:
        minVec = minVec16(minVec, chunk)
        maxVec = maxVec16(maxVec, chunk)
        scanPos += laneWidth
        continue
      let stopOffset = int(trailingZeros(cuint(nonDigitBits)))
      minDigit = reduceMinByte(minVec)
      maxDigit = reduceMaxByte(maxVec)
      for tailOffset in 0 ..< stopOffset:
        let code = ord(inputBuf[scanPos + tailOffset])
        if code < minDigit:
          minDigit = code
        if code > maxDigit:
          maxDigit = code
      inputPos = scanPos + stopOffset + 1
      finished = true
      break
    if not finished:
      minDigit = reduceMinByte(minVec)
      maxDigit = reduceMaxByte(maxVec)
      inputPos = scanPos
      while true:
        if inputPos >= inputLen:
          if not refillInput():
            break
        let nextChar = inputBuf[inputPos]
        inc inputPos
        if nextChar < '0' or nextChar > '9':
          break
        let code = ord(nextChar)
        if code < minDigit:
          minDigit = code
        elif code > maxDigit:
          maxDigit = code
  else:
    while true:
      if inputPos >= inputLen:
        if not refillInput():
          break
      let nextChar = inputBuf[inputPos]
      inc inputPos
      if nextChar < '0' or nextChar > '9':
        break
      let code = ord(nextChar)
      if code < minDigit:
        minDigit = code
      elif code > maxDigit:
        maxDigit = code
  emitAnswer(minDigit, maxDigit)

proc main() =
  let caseCount = readNextInt()
  for caseIdx in 0 ..< caseCount:
    let numberCount = readNextInt()
    for numberIdx in 0 ..< numberCount:
      classifyNextNumber()
  flushOutput()

main()
