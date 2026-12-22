{.push checks: off.}
{.passC: "-O3".}

const
  ModVal: int64 = 100000007'i64
  Inv2: int64 = 50000004'i64
  AlphaSize = 21
  InChunk = 1 shl 16
  OutChunk = 1 shl 18

var
  charToIdx: array[256, int]
  rawInput: string
  inputLen: int
  inputPos: int
  outBuf: string
  outPos: int

proc initCharMap() =
  for i in 0 .. 255:
    charToIdx[i] = -1
  let consonants = "BCDFGHJKLMNPQRSTVWXYZ"
  for idx in 0 ..< AlphaSize:
    let upper = ord(consonants[idx])
    charToIdx[upper] = idx
    charToIdx[upper + 32] = idx

proc loadInput() =
  rawInput = newString(InChunk)
  inputLen = 0
  inputPos = 0
  while true:
    if inputLen + InChunk > rawInput.len:
      rawInput.setLen(rawInput.len * 2)
    let got = stdin.readBuffer(addr rawInput[inputLen], InChunk)
    if got <= 0:
      break
    inputLen += got

proc skipSpaces() {.inline.} =
  while inputPos < inputLen and ord(rawInput[inputPos]) <= 32:
    inc inputPos

proc readInt(): int =
  skipSpaces()
  var val = 0
  while inputPos < inputLen:
    let ch = ord(rawInput[inputPos])
    if ch < ord('0') or ch > ord('9'):
      break
    val = val * 10 + (ch - ord('0'))
    inc inputPos
  return val

proc readEndpoints(firstIdx, lastIdx: var int): bool =
  skipSpaces()
  if inputPos >= inputLen:
    return false
  firstIdx = charToIdx[ord(rawInput[inputPos])]
  var lastChar = rawInput[inputPos]
  inc inputPos
  while inputPos < inputLen and ord(rawInput[inputPos]) > 32:
    lastChar = rawInput[inputPos]
    inc inputPos
  lastIdx = charToIdx[ord(lastChar)]
  return true

proc flushOut() =
  if outPos > 0:
    discard stdout.writeBuffer(addr outBuf[0], outPos)
    outPos = 0

proc writeLineInt64(val: int64) =
  if outPos + 32 > OutChunk:
    flushOut()
  var x = val
  var digits: array[32, char]
  var count = 0
  if x == 0:
    digits[0] = '0'
    count = 1
  else:
    while x > 0:
      let q = x div 10
      digits[count] = chr(ord('0') + int(x - q * 10))
      inc count
      x = q
  var i = count - 1
  while i >= 0:
    outBuf[outPos] = digits[i]
    inc outPos
    dec i
  outBuf[outPos] = '\n'
  inc outPos

proc trailingZeros(val: int): int {.inline.} =
  var x = val
  var cnt = 0
  while (x and 1) == 0:
    inc cnt
    x = x shr 1
  return cnt

proc computePermanent(counts: array[AlphaSize, array[AlphaSize, int64]]): int64 =
  var mat = counts
  var size = AlphaSize
  var factor: int64 = 1'i64

  while size > 0:
    var changed = false
    var row = 0
    while row < size:
      var nonzero = 0
      var onlyCol = 0
      for col in 0 ..< size:
        if mat[row][col] != 0:
          inc nonzero
          onlyCol = col
      if nonzero == 0:
        return 0'i64
      if nonzero == 1:
        factor = (factor * mat[row][onlyCol]) mod ModVal
        let last = size - 1
        if row != last:
          for col in 0 ..< size:
            mat[row][col] = mat[last][col]
        if onlyCol != last:
          for r in 0 ..< size:
            mat[r][onlyCol] = mat[r][last]
        dec size
        changed = true
        break
      inc row
    if changed:
      continue

    var col = 0
    while col < size:
      var nonzero = 0
      var onlyRow = 0
      for r in 0 ..< size:
        if mat[r][col] != 0:
          inc nonzero
          onlyRow = r
      if nonzero == 0:
        return 0'i64
      if nonzero == 1:
        factor = (factor * mat[onlyRow][col]) mod ModVal
        let last = size - 1
        if onlyRow != last:
          for c in 0 ..< size:
            mat[onlyRow][c] = mat[last][c]
        if col != last:
          for r in 0 ..< size:
            mat[r][col] = mat[r][last]
        dec size
        changed = true
        break
      inc col
    if not changed:
      break

  if size == 0:
    return factor
  if size == 1:
    return (factor * (mat[0][0] mod ModVal)) mod ModVal
  if size == 2:
    let ways = (mat[0][0] * mat[1][1] + mat[0][1] * mat[1][0]) mod ModVal
    return (factor * ways) mod ModVal

  var rowSum: array[AlphaSize, int64]
  var twoCol: array[AlphaSize, array[AlphaSize, int64]]
  for r in 0 ..< AlphaSize:
    rowSum[r] = 1'i64
  for r in 0 ..< size:
    var sumVal: int64 = 0'i64
    for c in 0 ..< size:
      let entry = mat[r][c]
      sumVal += entry
      twoCol[c][r] = entry + entry
    rowSum[r] = sumVal

  var total: int64 = 0'i64
  let limit = 1 shl (size - 1)
  var mask = 0

  let initP0 = (rowSum[0] * rowSum[1] * rowSum[2] * rowSum[3] * rowSum[4] * rowSum[5]) mod ModVal
  let initP1 = (rowSum[6] * rowSum[7] * rowSum[8] * rowSum[9] * rowSum[10] * rowSum[11]) mod ModVal
  let initP2 = (rowSum[12] * rowSum[13] * rowSum[14] * rowSum[15] * rowSum[16] * rowSum[17]) mod ModVal
  let initP3 = rowSum[18] * rowSum[19] * rowSum[20]
  total = (((initP0 * initP1) mod ModVal) * ((initP2 * initP3) mod ModVal)) mod ModVal

  var step = 1
  while step < limit:
    let bitIdx = trailingZeros(step)
    let bitMask = 1 shl bitIdx
    let col = bitIdx + 1
    mask = mask xor bitMask
    if (mask and bitMask) != 0:
      for r in 0 ..< size:
        rowSum[r] -= twoCol[col][r]
    else:
      for r in 0 ..< size:
        rowSum[r] += twoCol[col][r]
    let p0 = (rowSum[0] * rowSum[1] * rowSum[2] * rowSum[3] * rowSum[4] * rowSum[5]) mod ModVal
    let p1 = (rowSum[6] * rowSum[7] * rowSum[8] * rowSum[9] * rowSum[10] * rowSum[11]) mod ModVal
    let p2 = (rowSum[12] * rowSum[13] * rowSum[14] * rowSum[15] * rowSum[16] * rowSum[17]) mod ModVal
    let p3 = rowSum[18] * rowSum[19] * rowSum[20]
    let prod = (((p0 * p1) mod ModVal) * ((p2 * p3) mod ModVal)) mod ModVal
    if (step and 1) == 0:
      total += prod
    else:
      total -= prod
    inc step

  var rem = total mod ModVal
  if rem < 0:
    rem += ModVal

  var invScale: int64 = 1'i64
  for i in 1 ..< size:
    invScale = (invScale * Inv2) mod ModVal

  let permVal = (rem * invScale) mod ModVal
  return (factor * permVal) mod ModVal

proc main() =
  initCharMap()
  loadInput()
  outBuf = newString(OutChunk)
  outPos = 0

  let cityCount = readInt()
  if cityCount < AlphaSize:
    writeLineInt64(0'i64)
    flushOut()
    return

  var counts: array[AlphaSize, array[AlphaSize, int64]]
  for i in 0 ..< cityCount:
    var firstIdx = -1
    var lastIdx = -1
    if not readEndpoints(firstIdx, lastIdx):
      break
    if firstIdx >= 0 and lastIdx >= 0:
      inc counts[firstIdx][lastIdx]

  let answer = computePermanent(counts)
  writeLineInt64(answer)
  flushOut()

main()
