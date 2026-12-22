{.push checks: off.}
{.passC: "-O3".}

const
  maxDim = 1000
  maxPad = maxDim + 2
  maxCells = maxDim * ((maxDim + 1) shr 1)
  maxStates = maxCells shl 2
  maxNodes = maxDim shl 1
  maxStrideB = maxDim + 1
  flushBlockBytes = 1 shl 18
  stateUnvisited = 0'i32
  stateVisiting = -1'i32
  stateCycle = -2'i32

var
  blocked: array[maxPad * maxPad, uint8]
  memo: array[maxStates, int32]
  stackState: array[maxStates, int32]
  stackStep: array[maxStates, uint8]
  nextLaunch: array[maxNodes, int32]
  landCol: array[maxNodes, int32]
  edgeDist: array[maxNodes, int32]
  seenLaunch: array[maxNodes, int32]
  rectBest: array[maxStrideB * maxStrideB, int32]
  ansByLen: array[maxStrideB, int32]
  inputChunk: array[65536, char]
  inputData = ""
  outputBuffer = ""

proc readAllInput() =
  while true:
    let got = stdin.readBuffer(addr inputChunk[0], 65536)
    if got <= 0:
      break
    let oldLen = inputData.len
    inputData.setLen(oldLen + got)
    copyMem(addr inputData[oldLen], addr inputChunk[0], got)

var scanPos = 0

proc nextInt(): int =
  let n = inputData.len
  while scanPos < n and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var value = 0
  while scanPos < n and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + ord(inputData[scanPos]) - 48
    inc scanPos
  return value

proc nextClampedInt(limit: int): int =
  let n = inputData.len
  while scanPos < n and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var value = 0
  while scanPos < n and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    let digit = ord(inputData[scanPos]) - 48
    if value < limit:
      value = value * 10 + digit
      if value > limit:
        value = limit
    inc scanPos
  return value

proc appendInt(val: int) =
  var digits: array[16, char]
  var count = 0
  var v = val
  if v == 0:
    outputBuffer.add '0'
  else:
    while v > 0:
      let q = v div 10
      digits[count] = chr(48 + v - q * 10)
      v = q
      inc count
    while count > 0:
      dec count
      outputBuffer.add digits[count]
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc solve() =
  readAllInput()
  if inputData.len == 0:
    return
  let height = nextInt()
  let width = nextInt()
  let obsCount = nextInt()
  let stride = width + 2
  let padHeight = height + 2
  for x in 0..<padHeight:
    let rowOff = x * stride
    blocked[rowOff] = 1
    blocked[rowOff + width + 1] = 1
  let topOff = (height + 1) * stride
  for y in 0..<stride:
    blocked[topOff + y] = 1
  for i in 0..<obsCount:
    let ox = nextInt()
    let oy = nextInt()
    if ox >= 0 and ox < height and oy >= 0 and oy < width:
      blocked[(ox + 1) * stride + (oy + 1)] = 1

  let halfCols = (width + 1) shr 1
  let stateCount = (height * halfCols) shl 2
  let totalNodes = width shl 1

  for i in 0..<totalNodes:
    nextLaunch[i] = -1

  for parity in 0..1:
    if parity == 1:
      zeroMem(addr memo[0], stateCount * sizeof(int32))
    var y = parity
    while y < width:
      let startCell = y shr 1
      for dirBit in 0..1:
        let startDir = 2 or dirBit
        let nodeId = (y shl 1) or dirBit
        var top = 0
        var x = 0
        var cy = y
        var d = startDir
        var cell = startCell
        var cur = int32((cell shl 2) or d)
        var resLand = -1'i32
        var resDist = 0'i32
        while true:
          let m = memo[cur]
          if m != stateUnvisited:
            if m > 0:
              let packed = m - 1
              resLand = packed and 1023
              resDist = packed shr 10
            else:
              resLand = -1
            break
          memo[cur] = stateVisiting
          let dx = if (d and 2) != 0: 1 else: -1
          let dy = if (d and 1) != 0: 1 else: -1
          if x == 0 and dx == -1:
            resLand = int32(((cy shr 1) shl 1) or (d and 1))
            resDist = 0
            memo[cur] = resLand + 1
            break
          let bx = x + 1
          let by = cy + 1
          let rowCur = bx * stride + by
          let rowNext = rowCur + dx * stride
          let bv = blocked[rowNext] != 0
          let bh = blocked[rowCur + dy] != 0
          var stepW = 0'u8
          var nextState = cur
          if bv and bh:
            d = d xor 3
            nextState = int32((cell shl 2) or d)
          elif bv:
            d = d xor 2
            nextState = int32((cell shl 2) or d)
          elif bh:
            d = d xor 1
            nextState = int32((cell shl 2) or d)
          elif blocked[rowNext + dy] != 0:
            d = d xor 3
            nextState = int32((cell shl 2) or d)
          else:
            x += dx
            cy += dy
            cell = x * halfCols + (cy shr 1)
            nextState = int32((cell shl 2) or d)
            stepW = 1
          stackState[top] = cur
          stackStep[top] = stepW
          inc top
          cur = nextState
        if resLand < 0:
          for k in 0..<top:
            memo[stackState[k]] = stateCycle
          nextLaunch[nodeId] = -1
        else:
          var dist = resDist
          for k in countdown(top - 1, 0):
            dist += int32(stackStep[k])
            memo[stackState[k]] = ((dist shl 10) or resLand) + 1
          let lCol = (((int(resLand) shr 1) shl 1) or parity)
          let lDir = int(resLand) and 1
          var nextDir = lDir
          if lDir == 0 and lCol == 0:
            nextDir = 1
          elif lDir == 1 and lCol == width - 1:
            nextDir = 0
          landCol[nodeId] = int32(lCol)
          edgeDist[nodeId] = dist
          nextLaunch[nodeId] = int32((lCol shl 1) or nextDir)
      y += 2

  var stamp = 0'i32
  for u in 0..<totalNodes:
    inc stamp
    var cur = u
    var lo = u shr 1
    var hi = lo
    var curDist = 0'i32
    seenLaunch[cur] = stamp
    while true:
      let nxt = int(nextLaunch[cur])
      if nxt < 0:
        break
      let c = int(landCol[cur])
      let d = curDist + edgeDist[cur]
      if c < lo:
        let lLo = hi - lo + 1
        let lHi = width - 1 - c
        let idx = lLo * maxStrideB + lHi
        if d > rectBest[idx]:
          rectBest[idx] = d
        lo = c
      elif c > hi:
        let lLo = hi - lo + 1
        let lHi = c
        let idx = lLo * maxStrideB + lHi
        if d > rectBest[idx]:
          rectBest[idx] = d
        hi = c
      curDist = d
      cur = nxt
      if seenLaunch[cur] == stamp:
        break
      seenLaunch[cur] = stamp

  for lLo in 1..<width:
    var rowMax = 0'i32
    let rowOff = lLo * maxStrideB
    for lHi in countdown(width - 1, lLo):
      let v = rectBest[rowOff + lHi]
      if v > rowMax:
        rowMax = v
      if rowMax > ansByLen[lHi]:
        ansByLen[lHi] = rowMax

  let queryCount = nextInt()
  for q in 0..<queryCount:
    let length = nextClampedInt(width)
    if length >= 1 and length < width:
      appendInt(int(ansByLen[length]))
    else:
      appendInt(0)

  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0

solve()
