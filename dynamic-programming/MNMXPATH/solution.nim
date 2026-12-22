{.push checks: off.}
{.passC: "-O3".}

const
  InChunk = 1 shl 16
  OutChunk = 1 shl 18

var
  outBuf = newString(OutChunk)
  outPos = 0

proc loadStdin(): string =
  var data = newString(InChunk)
  var totalLen = 0
  while true:
    if totalLen + InChunk > data.len:
      data.setLen(data.len * 2)
    let got = stdin.readBuffer(addr data[totalLen], InChunk)
    if got <= 0:
      break
    totalLen += got
  data.setLen(totalLen)
  return data

proc nextInt(buf: string; pos: var int; value: var int): bool =
  let totalLen = buf.len
  while pos < totalLen and buf[pos] <= ' ':
    inc pos
  if pos >= totalLen:
    return false
  var acc = 0
  while pos < totalLen and buf[pos] >= '0' and buf[pos] <= '9':
    acc = acc * 10 + (ord(buf[pos]) - ord('0'))
    inc pos
  value = acc
  return true

proc scanBinaryStats(
  buf: string;
  pos: var int;
  bitLen: var int;
  oneCount: var int;
  firstZero: var int;
  lastZero: var int
): bool =
  let totalLen = buf.len
  while pos < totalLen and buf[pos] <= ' ':
    inc pos
  if pos >= totalLen:
    return false
  let startPos = pos
  var ones = 0
  var firstZ = -1
  var lastZ = -1
  while pos < totalLen and buf[pos] > ' ':
    let relIdx = pos - startPos
    if buf[pos] == '1':
      inc ones
    else:
      if firstZ == -1:
        firstZ = relIdx
      lastZ = relIdx
    inc pos
  bitLen = pos - startPos
  oneCount = ones
  firstZero = firstZ
  lastZero = lastZ
  return true

proc flushOut() =
  if outPos > 0:
    discard stdout.writeBuffer(addr outBuf[0], outPos)
    outPos = 0

proc appendInt(val: int) =
  var digits: array[16, char]
  var count = 0
  var rem = val
  if rem == 0:
    digits[0] = '0'
    count = 1
  else:
    while rem > 0:
      let nextRem = rem div 10
      digits[count] = chr(ord('0') + (rem - nextRem * 10))
      inc count
      rem = nextRem
  for idx in countdown(count - 1, 0):
    outBuf[outPos] = digits[idx]
    inc outPos

proc writePairLine(maxVal, minVal: int) =
  if outPos + 40 > OutChunk:
    flushOut()
  appendInt(maxVal)
  outBuf[outPos] = ' '
  inc outPos
  appendInt(minVal)
  outBuf[outPos] = '\n'
  inc outPos

proc computeMinMax(
  rowLen, rowOnes, rowFirstZero, rowLastZero: int;
  colLen, colOnes, colFirstZero, colLastZero: int;
  maxVal, minVal: var int
) =
  if rowOnes == 0 or colOnes == 0:
    maxVal = 0
    minVal = 0
    return
  maxVal = rowOnes + colOnes - 1
  if rowFirstZero == -1 and colFirstZero == -1:
    minVal = rowLen + colLen - 1
  elif rowFirstZero == -1:
    minVal = colOnes
  elif colFirstZero == -1:
    minVal = rowOnes
  else:
    let leadRows = rowFirstZero
    let leadCols = colFirstZero
    let tailRows = rowLen - 1 - rowLastZero
    let tailCols = colLen - 1 - colLastZero
    let enterCost = if leadRows < leadCols: leadRows else: leadCols
    let exitCost = if tailRows < tailCols: tailRows else: tailCols
    minVal = enterCost + exitCost

proc main() =
  let inputData = loadStdin()
  var pos = 0
  var testCount = 0
  if not nextInt(inputData, pos, testCount):
    return
  var rowCount = 0
  var colCount = 0
  var rowLen = 0
  var rowOnes = 0
  var rowFirstZero = -1
  var rowLastZero = -1
  var colLen = 0
  var colOnes = 0
  var colFirstZero = -1
  var colLastZero = -1
  var maxVal = 0
  var minVal = 0
  for caseIdx in 0 ..< testCount:
    if not nextInt(inputData, pos, rowCount):
      break
    if not scanBinaryStats(inputData, pos, rowLen, rowOnes, rowFirstZero, rowLastZero):
      break
    if not nextInt(inputData, pos, colCount):
      break
    if not scanBinaryStats(inputData, pos, colLen, colOnes, colFirstZero, colLastZero):
      break
    computeMinMax(
      rowLen, rowOnes, rowFirstZero, rowLastZero,
      colLen, colOnes, colFirstZero, colLastZero,
      maxVal, minVal
    )
    writePairLine(maxVal, minVal)
  flushOut()

main()
{.pop.}
