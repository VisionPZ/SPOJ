{.push checks: off.}
{.passC: "-O3".}

const
  ModVal: uint32 = 1000000007'u32
  ModVal64: uint64 = 1000000007'u64
  MaxK = 6
  MaxDim = 11
  MaxN = 1000
  InChunk = 1 shl 16
  OutChunk = 1 shl 18

var
  comb: array[MaxN + 2, array[MaxDim + 2, uint32]]
  waysGrid: array[MaxK + 1, array[MaxDim + 1, array[MaxDim + 1, uint32]]]
  coef: array[MaxK + 1, array[MaxDim + 1, array[MaxDim + 1, uint32]]]
  outBuf = newString(OutChunk)
  outPos = 0

proc addMod(dst: var uint32; val: uint32) {.inline.} =
  var sumVal = dst + val
  if sumVal >= ModVal:
    sumVal -= ModVal
  dst = sumVal

proc initComb() =
  for i in 0 .. MaxN + 1:
    comb[i][0] = 1'u32
    let limit = if i < MaxDim + 1: i else: MaxDim + 1
    for j in 1 .. limit:
      var sumVal = comb[i - 1][j - 1] + comb[i - 1][j]
      if sumVal >= ModVal:
        sumVal -= ModVal
      comb[i][j] = sumVal

proc enumStates(
  idx: int;
  width: int;
  prevDigit: int;
  activeCount: int;
  code: int;
  pow3: var array[MaxDim + 1, int];
  idOf: var seq[int32];
  codeOf: var seq[int32]
) =
  if idx == width:
    idOf[code] = int32(codeOf.len)
    codeOf.add(int32(code))
    return
  enumStates(idx + 1, width, 0, activeCount, code, pow3, idOf, codeOf)
  if activeCount < MaxK:
    enumStates(idx + 1, width, 1, activeCount + 1, code + pow3[idx], pow3, idOf, codeOf)
  if prevDigit == 1 or prevDigit == 2:
    enumStates(idx + 1, width, 2, activeCount, code + 2 * pow3[idx], pow3, idOf, codeOf)

proc solveGridDp(width: int) =
  var pow3: array[MaxDim + 1, int]
  pow3[0] = 1
  for i in 1 .. width:
    pow3[i] = pow3[i - 1] * 3
  let maxCode = pow3[width]
  var idOf = newSeq[int32](maxCode)
  for i in 0 ..< maxCode:
    idOf[i] = -1'i32
  var codeOf = newSeq[int32](0)
  enumStates(0, width, 0, 0, 0, pow3, idOf, codeOf)
  let stateCount = codeOf.len
  let stride = stateCount * 2
  var dp = newSeq[uint32]((MaxK + 1) * stride)
  var ndp = newSeq[uint32]((MaxK + 1) * stride)
  dp[int(idOf[0]) * 2] = 1'u32

  for row in 1 .. MaxDim:
    for col in 0 ..< width:
      let p3 = pow3[col]
      zeroMem(addr ndp[0], ndp.len * sizeof(uint32))
      for k in 0 .. MaxK:
        let layerBase = k * stride
        let nextLayerBase = (k + 1) * stride
        for stateIdx in 0 ..< stateCount:
          let v0 = dp[layerBase + stateIdx * 2]
          let v1 = dp[layerBase + stateIdx * 2 + 1]
          if (v0 or v1) == 0'u32:
            continue
          let code = int(codeOf[stateIdx])
          let digit = (code div p3) mod 3
          if digit == 0:
            var sum01 = v0 + v1
            if sum01 >= ModVal:
              sum01 -= ModVal
            addMod(ndp[layerBase + stateIdx * 2], sum01)
            if k < MaxK:
              let startIdx = int(idOf[code + p3])
              addMod(ndp[nextLayerBase + startIdx * 2 + 1], sum01)
            if v1 != 0'u32:
              let extIdx = int(idOf[code + 2 * p3])
              addMod(ndp[layerBase + extIdx * 2 + 1], v1)
          elif digit == 1:
            var sum01 = v0 + v1
            if sum01 >= ModVal:
              sum01 -= ModVal
            addMod(ndp[layerBase + stateIdx * 2], sum01)
            var dropCode = code - p3
            for scanCol in col + 1 ..< width:
              if (dropCode div pow3[scanCol]) mod 3 != 2:
                break
              dropCode -= 2 * pow3[scanCol]
            let dropIdx = int(idOf[dropCode])
            addMod(ndp[layerBase + dropIdx * 2], sum01)
            if k < MaxK:
              let startIdx = int(idOf[dropCode + p3])
              addMod(ndp[nextLayerBase + startIdx * 2 + 1], sum01)
            if v1 != 0'u32:
              let extIdx = int(idOf[dropCode + 2 * p3])
              addMod(ndp[layerBase + extIdx * 2 + 1], v1)
          else:
            addMod(ndp[layerBase + stateIdx * 2], v0)
      swap(dp, ndp)

    for k in 0 .. MaxK:
      let layerBase = k * stride
      var rowSum = 0'u32
      for stateIdx in 0 ..< stateCount:
        var merged = dp[layerBase + stateIdx * 2] + dp[layerBase + stateIdx * 2 + 1]
        if merged >= ModVal:
          merged -= ModVal
        dp[layerBase + stateIdx * 2] = merged
        dp[layerBase + stateIdx * 2 + 1] = 0'u32
        addMod(rowSum, merged)
      waysGrid[k][row][width] = rowSum

proc initCoefficients() =
  initComb()
  for width in 1 .. MaxDim:
    solveGridDp(width)
  var mid: array[MaxDim + 1, array[MaxDim + 1, uint32]]
  for k in 1 .. MaxK:
    for row in 1 .. MaxDim:
      for colSpan in 1 .. MaxDim:
        var val = waysGrid[k][row][colSpan].uint64
        for j in 1 ..< colSpan:
          let sub = (mid[row][j].uint64 * comb[colSpan + 1][j + 1].uint64) mod ModVal64
          val = (val + ModVal64 - sub) mod ModVal64
        mid[row][colSpan] = uint32(val)
    for rowSpan in 1 .. MaxDim:
      for colSpan in 1 .. MaxDim:
        var val = mid[rowSpan][colSpan].uint64
        for i in 1 ..< rowSpan:
          let sub = (coef[k][i][colSpan].uint64 * comb[rowSpan + 1][i + 1].uint64) mod ModVal64
          val = (val + ModVal64 - sub) mod ModVal64
        coef[k][rowSpan][colSpan] = uint32(val)

proc answerQuery(rows, cols, rects: int): uint32 =
  if rows * cols < rects:
    return 0'u32
  let maxR = if rows < 2 * rects - 1: rows else: 2 * rects - 1
  let maxC = if cols < 2 * rects - 1: cols else: 2 * rects - 1
  var total: uint64 = 0'u64
  for rowSpan in 1 .. maxR:
    let rowWays = comb[rows + 1][rowSpan + 1].uint64
    var inner: uint64 = 0'u64
    for colSpan in 1 .. maxC:
      let coeffVal = coef[rects][rowSpan][colSpan]
      if coeffVal != 0'u32:
        inner = (inner + coeffVal.uint64 * comb[cols + 1][colSpan + 1].uint64) mod ModVal64
    total = (total + rowWays * inner) mod ModVal64
  return uint32(total)

proc readAllInput(): string =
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

proc flushOut() =
  if outPos > 0:
    discard stdout.writeBuffer(addr outBuf[0], outPos)
    outPos = 0

proc writeUintLine(val: uint32) =
  if outPos + 32 > OutChunk:
    flushOut()
  var digits: array[16, char]
  var count = 0
  var rem = val
  if rem == 0'u32:
    digits[0] = '0'
    count = 1
  else:
    while rem > 0'u32:
      let nextRem = rem div 10'u32
      digits[count] = chr(ord('0') + int(rem - nextRem * 10'u32))
      inc count
      rem = nextRem
  for i in countdown(count - 1, 0):
    outBuf[outPos] = digits[i]
    inc outPos
  outBuf[outPos] = '\n'
  inc outPos

proc main() =
  initCoefficients()
  let inputData = readAllInput()
  var pos = 0
  var rows = 0
  var cols = 0
  var rects = 0
  while nextInt(inputData, pos, rows):
    if not nextInt(inputData, pos, cols):
      break
    if not nextInt(inputData, pos, rects):
      break
    writeUintLine(answerQuery(rows, cols, rects))
  flushOut()

main()
{.pop.}
