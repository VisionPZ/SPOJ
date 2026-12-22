{.push checks: off.}
{.passC: "-O3".}

const
  readChunkBytes = 1 shl 18
  outChunkBytes = 1 shl 18

type
  CharMask = array[4, uint64]
  RegexAtom = object
    mask: CharMask
    quant: uint8
    isStar: bool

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

proc flushOutput(outBuf: var string) =
  if outBuf.len > 0:
    discard stdout.writeBuffer(addr outBuf[0], outBuf.len)
    outBuf.setLen(0)

proc appendChar(outBuf: var string, ch: char) =
  if outBuf.len >= outChunkBytes:
    flushOutput(outBuf)
  let previousLen = outBuf.len
  outBuf.setLen(previousLen + 1)
  outBuf[previousLen] = ch

proc appendSlice(outBuf: var string, source: string, startIdx, endIdx: int) =
  var pos = startIdx
  while pos < endIdx:
    let avail = outChunkBytes - outBuf.len
    if avail <= 0:
      flushOutput(outBuf)
      continue
    var chunk = endIdx - pos
    if chunk > avail:
      chunk = avail
    let previousLen = outBuf.len
    outBuf.setLen(previousLen + chunk)
    for offset in 0 ..< chunk:
      outBuf[previousLen + offset] = source[pos + offset]
    pos += chunk

proc clearMask(mask: var CharMask) =
  mask[0] = 0'u64
  mask[1] = 0'u64
  mask[2] = 0'u64
  mask[3] = 0'u64

proc fillMask(mask: var CharMask) =
  mask[0] = not 0'u64
  mask[1] = not 0'u64
  mask[2] = not 0'u64
  mask[3] = not 0'u64

proc setMaskBit(mask: var CharMask, code: int) =
  let wordIdx = code shr 6
  mask[wordIdx] = mask[wordIdx] or (1'u64 shl (code and 63))

proc invertMask(mask: var CharMask) =
  mask[0] = not mask[0]
  mask[1] = not mask[1]
  mask[2] = not mask[2]
  mask[3] = not mask[3]

proc readEscapedByte(source: string, idx: var int, limit: int): int =
  if source[idx] == '\\' and idx + 1 < limit:
    result = ord(source[idx + 1])
    idx += 2
  else:
    result = ord(source[idx])
    idx += 1

proc compilePattern(source: string, patStart, patEnd: int,
                    parsed, atoms: var seq[RegexAtom]) =
  parsed.setLen(0)
  var idx = patStart
  while idx < patEnd:
    let ch = source[idx]
    if ch == '*' or ch == '+':
      if parsed.len > 0:
        let lastIdx = parsed.len - 1
        if ch == '*':
          parsed[lastIdx].quant = 1'u8
        elif parsed[lastIdx].quant == 0'u8:
          parsed[lastIdx].quant = 2'u8
        idx += 1
      else:
        var atom: RegexAtom
        clearMask(atom.mask)
        setMaskBit(atom.mask, ord(ch))
        atom.quant = 0'u8
        parsed.add(atom)
        idx += 1
    elif ch == '.':
      var atom: RegexAtom
      fillMask(atom.mask)
      atom.quant = 0'u8
      parsed.add(atom)
      idx += 1
    elif ch == '\\':
      var atom: RegexAtom
      clearMask(atom.mask)
      let code = readEscapedByte(source, idx, patEnd)
      setMaskBit(atom.mask, code)
      atom.quant = 0'u8
      parsed.add(atom)
    elif ch == '[':
      idx += 1
      var negated = false
      if idx < patEnd and source[idx] == '^':
        negated = true
        idx += 1
      var atom: RegexAtom
      clearMask(atom.mask)
      while idx < patEnd and source[idx] != ']':
        let lowCode = readEscapedByte(source, idx, patEnd)
        if idx < patEnd and source[idx] == '-' and
           idx + 1 < patEnd and source[idx + 1] != ']':
          idx += 1
          let highCode = readEscapedByte(source, idx, patEnd)
          var code = lowCode
          while code <= highCode:
            setMaskBit(atom.mask, code)
            code += 1
        else:
          setMaskBit(atom.mask, lowCode)
      if idx < patEnd and source[idx] == ']':
        idx += 1
      if negated:
        invertMask(atom.mask)
      atom.quant = 0'u8
      parsed.add(atom)
    else:
      var atom: RegexAtom
      clearMask(atom.mask)
      setMaskBit(atom.mask, ord(ch))
      atom.quant = 0'u8
      parsed.add(atom)
      idx += 1

  atoms.setLen(0)
  for i in 0 ..< parsed.len:
    var atom = parsed[i]
    if atom.quant == 0'u8:
      atom.isStar = false
      atoms.add(atom)
    elif atom.quant == 1'u8:
      atom.isStar = true
      atoms.add(atom)
    else:
      atom.isStar = false
      atoms.add(atom)
      atom.isStar = true
      atoms.add(atom)

proc findLeftmostLongest(source: string, textStart, textEnd: int,
                         atoms: seq[RegexAtom],
                         startPos, nextPos: var seq[int],
                         bestLeft, bestRight: var int): bool =
  let textLen = textEnd - textStart
  let atomCount = atoms.len
  let stateCount = atomCount + 1
  if startPos.len < stateCount:
    startPos.setLen(stateCount)
    nextPos.setLen(stateCount)
  let infPos = textLen + 1
  for j in 0 .. atomCount:
    startPos[j] = infPos
  var bestL = infPos
  var bestR = -1
  var pos = 0
  while true:
    if pos <= bestL and pos < startPos[0]:
      startPos[0] = pos
    for j in 0 ..< atomCount:
      if atoms[j].isStar and startPos[j] < startPos[j + 1]:
        startPos[j + 1] = startPos[j]
    let acceptStart = startPos[atomCount]
    if acceptStart < bestL:
      bestL = acceptStart
      bestR = pos
    elif acceptStart == bestL and bestL <= textLen:
      bestR = pos
    if pos == textLen:
      break
    for j in 0 .. atomCount:
      nextPos[j] = infPos
    let code = ord(source[textStart + pos])
    let wordIdx = code shr 6
    let bitMask = 1'u64 shl (code and 63)
    var limitStart = bestL
    if limitStart > textLen:
      limitStart = textLen
    var anyActive = false
    for j in 0 ..< atomCount:
      let origin = startPos[j]
      if origin <= limitStart and (atoms[j].mask[wordIdx] and bitMask) != 0'u64:
        anyActive = true
        if atoms[j].isStar:
          if origin < nextPos[j]:
            nextPos[j] = origin
        else:
          if origin < nextPos[j + 1]:
            nextPos[j + 1] = origin
    swap(startPos, nextPos)
    if not anyActive and pos >= bestL:
      break
    pos += 1
  if bestL <= textLen:
    bestLeft = bestL
    bestRight = bestR
    return true
  return false

proc readNextLine(source: string, cursor: var int,
                  lineStart, lineEnd: var int): bool =
  let totalLen = source.len
  if cursor >= totalLen:
    return false
  lineStart = cursor
  var pos = cursor
  while pos < totalLen and source[pos] != '\n':
    pos += 1
  lineEnd = pos
  if lineEnd > lineStart and source[lineEnd - 1] == '\r':
    lineEnd -= 1
  if pos < totalLen:
    cursor = pos + 1
  else:
    cursor = totalLen
  return true

proc isEndLine(source: string, lineStart, lineEnd: int): bool =
  result = (lineEnd - lineStart == 3) and
           source[lineStart] == 'e' and
           source[lineStart + 1] == 'n' and
           source[lineStart + 2] == 'd'

proc solve() =
  let inputData = readAllInput()
  var outBuf = newStringOfCap(outChunkBytes)
  var parsed = newSeqOfCap[RegexAtom](128)
  var atoms = newSeqOfCap[RegexAtom](128)
  var startPos = newSeqOfCap[int](128)
  var nextPos = newSeqOfCap[int](128)
  var cursor = 0
  var patStart = 0
  var patEnd = 0
  var textStart = 0
  var textEnd = 0
  while readNextLine(inputData, cursor, patStart, patEnd):
    if isEndLine(inputData, patStart, patEnd):
      break
    if not readNextLine(inputData, cursor, textStart, textEnd):
      break
    compilePattern(inputData, patStart, patEnd, parsed, atoms)
    var bestLeft = 0
    var bestRight = 0
    if findLeftmostLongest(inputData, textStart, textEnd, atoms,
                           startPos, nextPos, bestLeft, bestRight):
      appendSlice(outBuf, inputData, textStart, textStart + bestLeft)
      appendChar(outBuf, '(')
      appendSlice(outBuf, inputData, textStart + bestLeft, textStart + bestRight)
      appendChar(outBuf, ')')
      appendSlice(outBuf, inputData, textStart + bestRight, textEnd)
      appendChar(outBuf, '\n')
    else:
      appendSlice(outBuf, inputData, textStart, textEnd)
      appendChar(outBuf, '\n')
  flushOutput(outBuf)

solve()
