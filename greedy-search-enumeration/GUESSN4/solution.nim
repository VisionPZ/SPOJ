{.push checks: off.}
{.passC: "-O3".}

const
  FlushLimit = 65536
  GrayTable: array[4, uint64] = [0'u64, 1'u64, 3'u64, 2'u64]
  PentaSeeds: array[4, array[5, int]] = [
    [0, 1, 1, 1, 2],
    [0, 3, 1, 1, 0],
    [2, 1, 3, 1, 0],
    [2, 1, 1, 3, 2]
  ]
  GolayBase: array[5, int] = [0, 1, 2, 2, 1]

proc grayEncode(vec: array[5, int]): uint64 =
  var res = 0'u64
  for idx in 0..4:
    res = (res shl 2) or GrayTable[vec[idx] and 3]
  res

proc insertUnique(items: var seq[uint64]; value: uint64) =
  for existing in items:
    if existing == value:
      return
  items.add(value)

proc buildBest9(): seq[uint64] =
  var full10: seq[uint64] = @[]
  for seedIdx in 0..3:
    for shift in 0..4:
      var posVec: array[5, int]
      var negVec: array[5, int]
      for idx in 0..4:
        let val = PentaSeeds[seedIdx][(idx + shift) mod 5]
        posVec[idx] = val
        negVec[idx] = (4 - val) and 3
      insertUnique(full10, grayEncode(posVec))
      insertUnique(full10, grayEncode(negVec))
  result = newSeqOfCap[uint64](full10.len)
  for word in full10:
    result.add(word shr 1)

proc shortenByLowBit(code: seq[uint64]): seq[uint64] =
  result = @[]
  for word in code:
    if (word and 1'u64) == 0'u64:
      result.add(word shr 1)

proc buildJulin11(): seq[uint64] =
  var mat: array[6, array[6, int]]
  mat[0][0] = 0
  for col in 1..5:
    mat[0][col] = 1
  for row in 1..5:
    mat[row][0] = 1
    let shift = row - 1
    for col in 0..4:
      mat[row][col + 1] = GolayBase[(col + 5 - shift) mod 5]
  var seen = newSeq[bool](4096)
  result = @[]
  var msg: array[6, int]
  for codeNum in 0..728:
    var rem = codeNum
    var weight = 0
    var mask = 0'u64
    for idx in 0..5:
      let digit = rem mod 3
      rem = rem div 3
      msg[idx] = digit
      if digit != 0:
        mask = mask or (1'u64 shl idx)
        inc weight
    if weight <= 6:
      for col in 0..5:
        var acc = 0
        for row in 0..5:
          acc += msg[row] * mat[row][col]
        if (acc mod 3) != 0:
          mask = mask or (1'u64 shl (6 + col))
          inc weight
      if weight == 6 and not seen[int(mask)]:
        seen[int(mask)] = true
        result.add(mask shr 1)
  for idx in 0..5:
    let pairMask = 3'u64 shl (2 * idx)
    result.add(pairMask shr 1)
    result.add((4095'u64 xor pairMask) shr 1)

proc hasEvenParity(value: int): bool =
  var bits = value
  bits = bits xor (bits shr 16)
  bits = bits xor (bits shr 8)
  bits = bits xor (bits shr 4)
  bits = bits xor (bits shr 2)
  bits = bits xor (bits shr 1)
  (bits and 1) == 0

proc buildSloaneWhitehead(lenU, lenV, targetCount: int; codeV: seq[uint64]): seq[uint64] =
  result = newSeqOfCap[uint64](targetCount)
  let maskV = (1'u64 shl lenV) - 1'u64
  let limitU = 1 shl lenU
  for u in 0..<limitU:
    if not hasEvenParity(u):
      continue
    let shiftedU = uint64(u) shl lenV
    let lowU = uint64(u) and maskV
    for v in codeV:
      result.add(shiftedU or (lowU xor v))
      if result.len == targetCount:
        return

proc hammingLength(targetCount: int): int =
  var infoBits = 0
  var cap = 1'u64
  let needed = uint64(targetCount)
  while cap < needed:
    inc infoBits
    cap = cap shl 1
  var parityBits = 1
  while (1 shl parityBits) - 1 < infoBits + parityBits:
    inc parityBits
  infoBits + parityBits

proc buildHamming(queryCount, targetCount: int): seq[uint64] =
  result = newSeqOfCap[uint64](targetCount)
  var dataPos: seq[int] = @[]
  var parityPos: seq[int] = @[]
  var nextPow = 1
  for pos in 1..queryCount:
    if pos == nextPow:
      parityPos.add(pos)
      nextPow = nextPow shl 1
    else:
      dataPos.add(pos)
  let dataCount = dataPos.len
  let parityCount = parityPos.len
  for msg in 0..<targetCount:
    var word = 0'u64
    let msgU = uint64(msg)
    for idx in 0..<dataCount:
      if ((msgU shr idx) and 1'u64) != 0'u64:
        word = word or (1'u64 shl (dataPos[idx] - 1))
    for pIdx in 0..<parityCount:
      let pPos = parityPos[pIdx]
      var parityBit = 0'u64
      for idx in 0..<dataCount:
        let dPos = dataPos[idx]
        if (dPos and pPos) != 0 and ((msgU shr idx) and 1'u64) != 0'u64:
          parityBit = parityBit xor 1'u64
      if parityBit != 0'u64:
        word = word or (1'u64 shl (pPos - 1))
    result.add(word)

var inputData = ""
var lineBuf = ""
while readLine(stdin, lineBuf):
  inputData.add(lineBuf)
  inputData.add(' ')

var cursor = 0

proc nextInt(value: var int): bool =
  while cursor < inputData.len and inputData[cursor] <= ' ':
    inc cursor
  if cursor >= inputData.len:
    return false
  var acc = 0
  while cursor < inputData.len and inputData[cursor] > ' ':
    let ch = inputData[cursor]
    if ch >= '0' and ch <= '9':
      acc = acc * 10 + (ord(ch) - 48)
    inc cursor
  value = acc
  true

proc skipToken(): bool =
  while cursor < inputData.len and inputData[cursor] <= ' ':
    inc cursor
  if cursor >= inputData.len:
    return false
  while cursor < inputData.len and inputData[cursor] > ' ':
    inc cursor
  true

let best9 = buildBest9()
let best8 = shortenByLowBit(best9)
let julin11 = buildJulin11()
let julin10 = shortenByLowBit(julin11)

var outputBuf = ""

proc flushOutput() =
  if outputBuf.len > 0:
    stdout.write(outputBuf)
    outputBuf.setLen(0)

proc emitQueries(queryCount, targetCount: int; codewords: seq[uint64]) =
  outputBuf.add($queryCount)
  outputBuf.add('\n')
  var rowBuf = newString(targetCount)
  for bitIdx in 0..<queryCount:
    for colIdx in 0..<targetCount:
      let bitVal = int((codewords[colIdx] shr bitIdx) and 1'u64)
      rowBuf[colIdx] = chr(48 + bitVal)
    outputBuf.add(rowBuf)
    outputBuf.add('\n')
    if outputBuf.len >= FlushLimit:
      flushOutput()

proc solveCase(targetCount: int) =
  var queryCount = 0
  var codewords: seq[uint64]
  if targetCount <= 16:
    queryCount = hammingLength(targetCount)
    codewords = buildHamming(queryCount, targetCount)
  elif targetCount <= 20:
    queryCount = 8
    codewords = best8
  elif targetCount <= 32:
    queryCount = 9
    codewords = buildHamming(9, targetCount)
  elif targetCount <= 40:
    queryCount = 9
    codewords = best9
  elif targetCount <= 64:
    queryCount = 10
    codewords = buildHamming(10, targetCount)
  elif targetCount <= 72:
    queryCount = 10
    codewords = julin10
  elif targetCount <= 128:
    queryCount = 11
    codewords = buildHamming(11, targetCount)
  elif targetCount <= 144:
    queryCount = 11
    codewords = julin11
  elif targetCount <= 2048:
    queryCount = hammingLength(targetCount)
    codewords = buildHamming(queryCount, targetCount)
  elif targetCount <= 2560:
    queryCount = 16
    codewords = buildSloaneWhitehead(8, 8, targetCount, best8)
  elif targetCount <= 4096:
    queryCount = 17
    codewords = buildHamming(17, targetCount)
  elif targetCount <= 5120:
    queryCount = 17
    codewords = buildSloaneWhitehead(9, 8, targetCount, best8)
  elif targetCount <= 8192:
    queryCount = 18
    codewords = buildHamming(18, targetCount)
  elif targetCount <= 10240:
    queryCount = 18
    codewords = buildSloaneWhitehead(9, 9, targetCount, best9)
  elif targetCount <= 16384:
    queryCount = 19
    codewords = buildHamming(19, targetCount)
  elif targetCount <= 20480:
    queryCount = 19
    codewords = buildSloaneWhitehead(10, 9, targetCount, best9)
  elif targetCount <= 32768:
    queryCount = 20
    codewords = buildHamming(20, targetCount)
  elif targetCount <= 36864:
    queryCount = 20
    codewords = buildSloaneWhitehead(10, 10, targetCount, julin10)
  else:
    queryCount = hammingLength(targetCount)
    codewords = buildHamming(queryCount, targetCount)
  emitQueries(queryCount, targetCount, codewords)

var caseCount = 0
if nextInt(caseCount):
  for caseIdx in 0..<caseCount:
    var targetCount = 0
    if not nextInt(targetCount) or not skipToken():
      break
    solveCase(targetCount)

flushOutput()
