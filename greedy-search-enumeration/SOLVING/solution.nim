{.push checks: off.}
{.passC: "-O3".}

const
  maxSide = 10
  maxCells = maxSide * maxSide
  stateCap = maxCells * 128
  flushBytes = 1 shl 18
  zeroDigit = 48
  moveChars = ['U', 'D', 'L', 'R']
  dirRow = [-1, 1, 0, 0]
  dirCol = [0, 0, -1, 1]
  invDir = [1, 0, 3, 2]

var
  inputData, outputBuffer, moveSeq: string
  scanPos, side, cells, holeIdx: int
  board, tilePos, goalRow, goalCol, rowOf, colOf: array[maxCells, int]
  locked: array[maxCells, bool]
  bfsStamp, pairStamp, boxStamp: int
  seen, queue, parent, mvDir, hPath, boxPos: array[maxCells, int]
  pSeen: array[stateCap, int32]
  pQueue, pParent: array[stateCap, int16]
  pMove: array[stateCap, int8]
  pRev: array[2048, int8]
  idaNodes, idaLimit, idaDepth, subStart: int
  idaFound: bool
  idaStack: array[256, int]
  boxCells: array[8, int]
  bSeen, bQueue, bParent, bMove: array[512, int]

proc readAll() =
  var line = ""
  while readLine(stdin, line):
    inputData.add line
    inputData.add '\n'

proc nextInt(): int =
  while scanPos < inputData.len and (ord(inputData[scanPos]) < zeroDigit or ord(inputData[scanPos]) > 57):
    inc scanPos
  while scanPos < inputData.len:
    let digit = ord(inputData[scanPos]) - zeroDigit
    if digit < 0 or digit > 9: break
    result = result * 10 + digit
    inc scanPos

proc flushOut() =
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc stepHole(dir: int) =
  let nextIdx = holeIdx + dirRow[dir] * side + dirCol[dir]
  let moved = board[nextIdx]
  board[holeIdx] = moved
  board[nextIdx] = 0
  tilePos[moved] = holeIdx
  tilePos[0] = nextIdx
  holeIdx = nextIdx
  if moveSeq.len > 0 and moveSeq[moveSeq.len - 1] == moveChars[invDir[dir]]:
    moveSeq.setLen(moveSeq.len - 1)
  else:
    moveSeq.add moveChars[dir]

proc moveHole(dest: int) =
  if holeIdx == dest: return
  inc bfsStamp
  var head = 0
  var tail = 1
  queue[0] = holeIdx
  seen[holeIdx] = bfsStamp
  while head < tail:
    let cur = queue[head]
    inc head
    let row = rowOf[cur]
    let col = colOf[cur]
    for dir in 0..3:
      let nr = row + dirRow[dir]
      let nc = col + dirCol[dir]
      if nr < 0 or nr >= side or nc < 0 or nc >= side: continue
      let nxt = nr * side + nc
      if locked[nxt] or seen[nxt] == bfsStamp: continue
      seen[nxt] = bfsStamp
      parent[nxt] = cur
      mvDir[nxt] = dir
      if nxt == dest:
        head = tail
        break
      queue[tail] = nxt
      inc tail
  var cnt = 0
  var cur = dest
  while cur != holeIdx:
    hPath[cnt] = mvDir[cur]
    inc cnt
    cur = parent[cur]
  for i in countdown(cnt - 1, 0):
    stepHole(hPath[i])

proc moveTile(val, dest: int) =
  let startT = tilePos[val]
  if startT == dest: return
  inc pairStamp
  let stamp32 = int32(pairStamp)
  let startS = (startT shl 7) or holeIdx
  var head = 0
  var tail = 1
  pQueue[0] = int16(startS)
  pSeen[startS] = stamp32
  var goalS = -1
  while head < tail:
    let state = int(pQueue[head])
    inc head
    let tIdx = state shr 7
    let hIdx = state and 127
    for dir in 0..3:
      let nr = rowOf[hIdx] + dirRow[dir]
      let nc = colOf[hIdx] + dirCol[dir]
      if nr < 0 or nr >= side or nc < 0 or nc >= side: continue
      let nh = nr * side + nc
      if locked[nh]: continue
      let nt = if nh == tIdx: hIdx else: tIdx
      let nxtS = (nt shl 7) or nh
      if pSeen[nxtS] == stamp32: continue
      pSeen[nxtS] = stamp32
      pParent[nxtS] = int16(state)
      pMove[nxtS] = int8(dir)
      if nt == dest:
        goalS = nxtS
        head = tail
        break
      pQueue[tail] = int16(nxtS)
      inc tail
  var cnt = 0
  var cur = goalS
  while cur != startS:
    pRev[cnt] = pMove[cur]
    inc cnt
    cur = int(pParent[cur])
  for i in countdown(cnt - 1, 0): stepHole(int(pRev[i]))

proc solveBox(valA, destA, valB, destB: int) =
  for i in 0..cells - 1: boxPos[i] = -1
  for i in 0..7: boxPos[boxCells[i]] = i
  let startS = (boxPos[holeIdx] shl 6) or (boxPos[tilePos[valA]] shl 3) or boxPos[tilePos[valB]]
  let goalA = boxPos[destA]
  let goalB = boxPos[destB]
  inc boxStamp
  var head = 0
  var tail = 1
  bQueue[0] = startS
  bSeen[startS] = boxStamp
  var goalS = -1
  while head < tail:
    let state = bQueue[head]
    inc head
    let h = (state shr 6) and 7
    let pA = (state shr 3) and 7
    let pB = state and 7
    if pA == goalA and pB == goalB:
      goalS = state
      break
    let cell = boxCells[h]
    let row = rowOf[cell]
    let col = colOf[cell]
    for dir in 0..3:
      let nr = row + dirRow[dir]
      let nc = col + dirCol[dir]
      if nr < 0 or nr >= side or nc < 0 or nc >= side: continue
      let nh = boxPos[nr * side + nc]
      if nh < 0: continue
      let nA = if nh == pA: h else: pA
      let nB = if nh == pB: h else: pB
      let nxtS = (nh shl 6) or (nA shl 3) or nB
      if bSeen[nxtS] == boxStamp: continue
      bSeen[nxtS] = boxStamp
      bParent[nxtS] = state
      bMove[nxtS] = dir
      bQueue[tail] = nxtS
      inc tail
  var cnt = 0
  var cur = goalS
  while cur != startS:
    pRev[cnt] = int8(bMove[cur])
    inc cnt
    cur = bParent[cur]
  for i in countdown(cnt - 1, 0):
    stepHole(int(pRev[i]))

proc subDist(): int =
  for row in subStart..side - 1:
    var maxCol = -1
    for col in subStart..side - 1:
      let val = board[row * side + col]
      if val != 0:
        result += abs(row - goalRow[val]) + abs(col - goalCol[val])
        if goalRow[val] == row:
          if goalCol[val] > maxCol: maxCol = goalCol[val]
          else: result += 2
  for col in subStart..side - 1:
    var maxRow = -1
    for row in subStart..side - 1:
      let val = board[row * side + col]
      if val != 0 and goalCol[val] == col:
        if goalRow[val] > maxRow: maxRow = goalRow[val]
        else: result += 2

proc idaDfs(depth, prevDir, budget: int): int =
  inc idaNodes
  if idaNodes > budget: return 1000000
  let hCost = subDist()
  let fCost = depth + hCost
  if fCost > idaLimit: return fCost
  if hCost == 0:
    idaFound = true
    idaDepth = depth
    return 0
  result = 1000000
  let hr = rowOf[holeIdx]
  let hc = colOf[holeIdx]
  for dir in 0..3:
    if prevDir >= 0 and dir == invDir[prevDir]: continue
    let nr = hr + dirRow[dir]
    let nc = hc + dirCol[dir]
    if nr < subStart or nr >= side or nc < subStart or nc >= side: continue
    let nxt = nr * side + nc
    let oldH = holeIdx
    let moved = board[nxt]
    board[oldH] = moved
    board[nxt] = 0
    tilePos[moved] = oldH
    tilePos[0] = nxt
    holeIdx = nxt
    idaStack[depth] = dir
    let bound = idaDfs(depth + 1, dir, budget)
    holeIdx = oldH
    board[nxt] = moved
    board[oldH] = 0
    tilePos[moved] = nxt
    tilePos[0] = oldH
    if idaFound: return 0
    if bound < result: result = bound
    if idaNodes > budget: return 1000000

proc tryIda(startPos, budget: int): bool =
  subStart = startPos
  idaLimit = subDist()
  if idaLimit == 0: return true
  if side - startPos >= 4 and idaLimit > 36: return false
  idaNodes = 0
  idaFound = false
  while idaNodes <= budget:
    let nextLim = idaDfs(0, -1, budget)
    if idaFound:
      for i in 0..idaDepth - 1: stepHole(idaStack[i])
      return true
    if nextLim >= 1000000: return false
    idaLimit = nextLim
  false

proc placePair(idxA, idxB, parkB, holeDest, pushDir: int) =
  let valA = idxA + 1
  let valB = idxB + 1
  if board[idxA] != valA or board[idxB] != valB:
    moveTile(valA, idxB)
    if tilePos[valB] != idxA and holeIdx == idxA: stepHole(pushDir)
    locked[idxB] = true
    locked[idxA] = true
    if tilePos[valB] != idxA:
      moveTile(valB, parkB)
      locked[idxA] = false
      let posB = tilePos[valB]
      locked[posB] = true
      moveHole(holeDest)
      locked[posB] = false
    else:
      moveHole(holeDest)
      locked[idxA] = false
    locked[idxB] = false
    solveBox(valA, idxA, valB, idxB)
  locked[idxA] = true
  locked[idxB] = true

proc solveCase() =
  side = nextInt()
  cells = side * side
  moveSeq.setLen 0
  for i in 0..cells - 1:
    rowOf[i] = i div side
    colOf[i] = i mod side
    let val = nextInt()
    board[i] = val
    tilePos[val] = i
    locked[i] = false
    if val == 0:
      holeIdx = i
      goalRow[0] = side - 1
      goalCol[0] = side - 1
    else:
      goalRow[val] = (val - 1) div side
      goalCol[val] = (val - 1) mod side
  if side == 3:
    discard tryIda(0, 500000)
  elif not tryIda(0, 8000):
    for layer in 0..side - 4:
      for col in layer..side - 3:
        let dest = layer * side + col
        moveTile(dest + 1, dest)
        locked[dest] = true
      let baseR = layer * side + side - 2
      boxCells = [baseR, baseR + 1, baseR + side - 1, baseR + side, baseR + side + 1,
        baseR + 2 * side - 1, baseR + 2 * side, baseR + 2 * side + 1]
      placePair(baseR, baseR + 1, baseR + side + 1, baseR + side, 1)
      for row in layer + 1..side - 3:
        let dest = row * side + layer
        moveTile(dest + 1, dest)
        locked[dest] = true
      let baseC = (side - 2) * side + layer
      boxCells = [baseC, baseC + side, baseC - side + 1, baseC + 1, baseC + side + 1,
        baseC - side + 2, baseC + 2, baseC + side + 2]
      placePair(baseC, baseC + side, baseC + side + 1, baseC + 1, 3)
    discard tryIda(side - 3, 500000)
  outputBuffer.add moveSeq
  outputBuffer.add '\n'

readAll()
let caseCount = nextInt()
for i in 0..caseCount - 1:
  solveCase()
  if outputBuffer.len >= flushBytes: flushOut()
flushOut()
