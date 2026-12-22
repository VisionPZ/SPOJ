{.push checks: off.}
{.passC: "-O3".}

import math

proc ctz64(val: uint64): cint {.importc: "__builtin_ctzll", nodecl.}

type
  Orientation = object
    rawMask: uint16
    trimMask: uint16
    rowMask: array[3, uint8]
    firstCol: int
    minR: int
    minC: int
    trimW: int
    trimH: int
    transId: int
    area: int

  LatticePlan = object
    valid: bool
    isPair: bool
    orientA: int
    orientB: int
    dxB: int
    dyB: int
    periodX: int
    periodY: int
    shiftX: int
    blockW: int
    blockH: int
    covered: int
    density: float

  ShapeDef = object
    id: int
    area: int
    orients: seq[Orientation]
    lattice: LatticePlan

  Placement = object
    shapeIdx: int
    transId: int
    posX: int
    posY: int

  PackingResult = object
    valid: bool
    area: int
    width: int
    height: int
    items: seq[Placement]

  Challenge = object
    counts: seq[int]
    totalShapes: int
    totalArea: int

  BitGrid = object
    width: int
    height: int
    wordsPerRow: int
    cells: seq[uint64]

const
  dx4: array[4, int] = [1, -1, 0, 0]
  dy4: array[4, int] = [0, 0, 1, -1]
  initialReadCap = 65536
  writeFlushCap = 131072

var
  inputBuf: string
  inputLen: int
  outBuf: string
  shapes: seq[ShapeDef]
  challenges: seq[Challenge]
  workGrid: BitGrid
  bestItemsScratch: seq[Placement]
  trialItems: seq[Placement]
  remCounts: seq[int]
  initCounts: seq[int]
  activeList: seq[int]
  activePos: seq[int]
  peeledList: seq[int]
  peeledOrder: seq[int]
  peelGrid: BitGrid
  peelItems: seq[Placement]

proc readAllStdin() =
  inputBuf = newString(initialReadCap)
  inputLen = 0
  while true:
    let avail = inputBuf.len - inputLen
    if avail < 32768:
      inputBuf.setLen(inputBuf.len * 2)
    let got = stdin.readBuffer(addr inputBuf[inputLen], inputBuf.len - inputLen)
    if got <= 0:
      break
    inc inputLen, got

proc flushOut() =
  if outBuf.len > 0:
    var written = 0
    while written < outBuf.len:
      let sent = stdout.writeBuffer(addr outBuf[written], outBuf.len - written)
      if sent <= 0:
        break
      inc written, sent
    outBuf.setLen(0)

proc appendChar(ch: char) {.inline.} =
  if outBuf.len >= writeFlushCap:
    flushOut()
  outBuf.add(ch)

proc appendNonNegInt(num: int) {.inline.} =
  if outBuf.len + 24 >= writeFlushCap:
    flushOut()
  if num == 0:
    outBuf.add('0')
    return
  var digits: array[24, char]
  var idx = 0
  var cur = num
  while cur > 0:
    let q = cur div 10
    digits[idx] = char(48 + (cur - q * 10))
    cur = q
    inc idx
  while idx > 0:
    dec idx
    outBuf.add(digits[idx])

proc appendSignedInt(num: int) {.inline.} =
  if num < 0:
    appendChar('-')
    appendNonNegInt(-num)
  else:
    appendNonNegInt(num)

proc appendPlacementLine(boxId: int, transId: int, posX: int, posY: int) {.inline.} =
  appendNonNegInt(boxId)
  appendChar(' ')
  appendNonNegInt(transId)
  appendChar(' ')
  appendSignedInt(posX)
  appendChar(' ')
  appendSignedInt(posY)
  appendChar('\n')

proc transformCell(base: array[3, array[3, bool]], transId: int, row: int, col: int): bool {.inline.} =
  case transId
  of 0: return base[row][col]
  of 1: return base[row][2 - col]
  of 2: return base[2 - row][col]
  of 3: return base[2 - col][row]
  of 4: return base[2 - row][2 - col]
  of 5: return base[col][2 - row]
  of 6: return base[col][row]
  else: return base[2 - col][2 - row]

proc buildOrientation(base: array[3, array[3, bool]], transId: int): Orientation =
  var rawMask = 0'u16
  var minR = 3
  var maxR = -1
  var minC = 3
  var maxC = -1
  var area = 0
  for row in 0..2:
    for col in 0..2:
      if transformCell(base, transId, row, col):
        rawMask = rawMask or (1'u16 shl (row * 3 + col))
        if row < minR: minR = row
        if row > maxR: maxR = row
        if col < minC: minC = col
        if col > maxC: maxC = col
        inc area
  result.rawMask = rawMask
  result.transId = transId
  result.area = area
  if area == 0:
    result.minR = 0
    result.minC = 0
    result.trimW = 0
    result.trimH = 0
    result.trimMask = 0'u16
    result.firstCol = 0
    return
  result.minR = minR
  result.minC = minC
  result.trimH = maxR - minR + 1
  result.trimW = maxC - minC + 1
  var trimMask = 0'u16
  var firstCol = 3
  for row in minR..maxR:
    let tr = row - minR
    var rm = 0'u8
    for col in minC..maxC:
      if transformCell(base, transId, row, col):
        let tc = col - minC
        rm = rm or uint8(1 shl tc)
        trimMask = trimMask or (1'u16 shl (tr * 3 + tc))
        if tr == 0 and tc < firstCol:
          firstCol = tc
    result.rowMask[tr] = rm
  result.trimMask = trimMask
  result.firstCol = firstCol

proc orientsOverlap(oa: Orientation, xa: int, ya: int, ob: Orientation, xb: int, yb: int): bool {.inline.} =
  for ra in 0..<oa.trimH:
    let gy = ya + ra
    let rb = gy - yb
    if rb >= 0 and rb < ob.trimH:
      let ma = uint32(oa.rowMask[ra])
      let mb = uint32(ob.rowMask[rb])
      if xa >= xb:
        if ((ma shl (xa - xb)) and mb) != 0'u32:
          return true
      else:
        if (ma and (mb shl (xb - xa))) != 0'u32:
          return true
  return false

proc checkTileOverlapNeg(oa: Orientation, ob: Orientation, hasB: bool, dxB: int, dyB: int,
                         px: int, py: int, sx: int): bool =
  for ky in -5..5:
    let oy = ky * py
    let oxShift = ky * sx
    for kx in -6..6:
      let ox = oxShift + kx * px
      if kx != 0 or ky != 0:
        if orientsOverlap(oa, 0, 0, oa, ox, oy):
          return true
        if hasB:
          if orientsOverlap(ob, dxB, dyB, ob, ox + dxB, oy + dyB):
            return true
          if orientsOverlap(oa, 0, 0, ob, ox + dxB, oy + dyB):
            return true
      else:
        if hasB and orientsOverlap(oa, 0, 0, ob, dxB, dyB):
          return true
  return false

proc computeLatticePlan(shape: ShapeDef): LatticePlan =
  result.valid = false
  result.density = 0.0
  if shape.area == 0 or shape.orients.len == 0:
    return
  let areaF = float(shape.area)
  var bestRatio = 0.0
  for i in 0..<shape.orients.len:
    let oa = shape.orients[i]
    for px in 1..oa.trimW:
      for py in 1..oa.trimH:
        let ratio = areaF / float(px * py)
        if ratio <= bestRatio + 1e-9 or ratio > 1.0001:
          continue
        for sx in 0..<px:
          if not checkTileOverlapNeg(oa, oa, false, 0, 0, px, py, sx):
            bestRatio = ratio
            result.valid = true
            result.isPair = false
            result.orientA = i
            result.orientB = i
            result.dxB = 0
            result.dyB = 0
            result.periodX = px
            result.periodY = py
            result.shiftX = sx
            result.blockW = oa.trimW
            result.blockH = oa.trimH
            result.covered = shape.area
            result.density = ratio
            break
  for i in 0..<shape.orients.len:
    let oa = shape.orients[i]
    for j in 0..<shape.orients.len:
      let ob = shape.orients[j]
      for dyB in -2..2:
        for dxB in 0..3:
          if dxB == 0 and dyB == 0:
            continue
          if orientsOverlap(oa, 0, 0, ob, dxB, dyB):
            continue
          let minPx = max(1, (2 * shape.area + 5) div 6)
          let maxPx = max(oa.trimW, dxB + ob.trimW) + 1
          let maxPy = max(oa.trimH, max(0, dyB) + ob.trimH) + 1
          for px in minPx..maxPx:
            for py in 1..maxPy:
              let ratio = float(2 * shape.area) / float(px * py)
              if ratio <= bestRatio + 1e-9 or ratio > 1.0001:
                continue
              if not checkTileOverlapNeg(oa, ob, true, dxB, dyB, px, py, 0):
                bestRatio = ratio
                result.valid = true
                result.isPair = true
                result.orientA = i
                result.orientB = j
                result.dxB = dxB
                result.dyB = dyB
                result.periodX = px
                result.periodY = py
                result.shiftX = 0
                result.blockW = max(oa.trimW, dxB + ob.trimW)
                result.blockH = max(oa.trimH, dyB + ob.trimH) - min(0, dyB)
                result.covered = 2 * shape.area
                result.density = ratio
              elif py >= 2:
                let halfSx = px div 2
                if halfSx > 0 and not checkTileOverlapNeg(oa, ob, true, dxB, dyB, px, py, halfSx):
                  bestRatio = ratio
                  result.valid = true
                  result.isPair = true
                  result.orientA = i
                  result.orientB = j
                  result.dxB = dxB
                  result.dyB = dyB
                  result.periodX = px
                  result.periodY = py
                  result.shiftX = halfSx
                  result.blockW = max(oa.trimW, dxB + ob.trimW)
                  result.blockH = max(oa.trimH, dyB + ob.trimH) - min(0, dyB)
                  result.covered = 2 * shape.area
                  result.density = ratio

proc addShapeFromLines(shapeId: int, gridLines: array[3, string]) =
  var base: array[3, array[3, bool]]
  var area = 0
  for row in 0..2:
    let line = gridLines[row]
    for col in 0..2:
      if col < line.len and line[col] == '#':
        base[row][col] = true
        inc area
      else:
        base[row][col] = false
  var shape: ShapeDef
  shape.id = shapeId
  shape.area = area
  shape.orients = @[]
  for transId in 0..7:
    let orient = buildOrientation(base, transId)
    var seen = false
    for existing in shape.orients:
      if existing.trimMask == orient.trimMask:
        seen = true
        break
    if not seen:
      shape.orients.add(orient)
  shape.lattice = computeLatticePlan(shape)
  if shapes.len <= shapeId:
    let oldLen = shapes.len
    shapes.setLen(shapeId + 1)
    for idx in oldLen..shapeId:
      shapes[idx].id = idx
      shapes[idx].area = 0
      shapes[idx].orients = @[]
      shapes[idx].lattice.valid = false
  shapes[shapeId] = shape

proc parseInput() =
  shapes = @[]
  challenges = @[]
  var pos = 0
  var pendingLines: array[3, string]
  var pendingCount = 0
  var hasPendingShape = false
  var nextShapeId = 0
  var inChallenges = false
  while pos < inputLen:
    let lineStart = pos
    while pos < inputLen and inputBuf[pos] != '\n':
      inc pos
    var lineEnd = pos
    if pos < inputLen and inputBuf[pos] == '\n':
      inc pos
    while lineEnd > lineStart and (inputBuf[lineEnd - 1] == '\r' or inputBuf[lineEnd - 1] == ' ' or inputBuf[lineEnd - 1] == '\t'):
      dec lineEnd
    var startIdx = lineStart
    while startIdx < lineEnd and (inputBuf[startIdx] == ' ' or inputBuf[startIdx] == '\t'):
      inc startIdx
    if startIdx >= lineEnd:
      if not inChallenges and hasPendingShape and pendingCount > 0:
        while pendingCount < 3:
          pendingLines[pendingCount] = "..."
          inc pendingCount
        addShapeFromLines(nextShapeId, pendingLines)
        inc nextShapeId
        hasPendingShape = false
        pendingCount = 0
      continue
    if not inChallenges:
      var hasX = false
      var colonPos = -1
      for idx in startIdx..<lineEnd:
        if inputBuf[idx] == 'x' or inputBuf[idx] == 'X':
          hasX = true
        elif inputBuf[idx] == ':' and colonPos < 0:
          colonPos = idx
      if hasX:
        if hasPendingShape and pendingCount > 0:
          while pendingCount < 3:
            pendingLines[pendingCount] = "..."
            inc pendingCount
          addShapeFromLines(nextShapeId, pendingLines)
          inc nextShapeId
          hasPendingShape = false
          pendingCount = 0
        inChallenges = true
      elif colonPos >= 0:
        if hasPendingShape and pendingCount > 0:
          while pendingCount < 3:
            pendingLines[pendingCount] = "..."
            inc pendingCount
          addShapeFromLines(nextShapeId, pendingLines)
          inc nextShapeId
          pendingCount = 0
        hasPendingShape = true
        continue
      else:
        if pendingCount < 3:
          var rowStr = newString(lineEnd - startIdx)
          for k in 0..<(lineEnd - startIdx):
            rowStr[k] = inputBuf[startIdx + k]
          pendingLines[pendingCount] = rowStr
          inc pendingCount
          hasPendingShape = true
        continue
    if inChallenges:
      var colonPos = -1
      for idx in startIdx..<lineEnd:
        if inputBuf[idx] == ':':
          colonPos = idx
          break
      var scan = startIdx
      var skipInts = 0
      if colonPos >= 0:
        scan = colonPos + 1
      else:
        skipInts = 2
      var chObj: Challenge
      chObj.counts = @[]
      chObj.totalShapes = 0
      chObj.totalArea = 0
      var shapeIdx = 0
      while scan < lineEnd:
        while scan < lineEnd and (inputBuf[scan] < '0' or inputBuf[scan] > '9'):
          inc scan
        if scan >= lineEnd:
          break
        var cnt = 0
        while scan < lineEnd and inputBuf[scan] >= '0' and inputBuf[scan] <= '9':
          cnt = cnt * 10 + (int(inputBuf[scan]) - 48)
          inc scan
        if skipInts > 0:
          dec skipInts
          continue
        chObj.counts.add(cnt)
        inc chObj.totalShapes, cnt
        if shapeIdx < shapes.len:
          inc chObj.totalArea, cnt * shapes[shapeIdx].area
        inc shapeIdx
      if skipInts == 0 and chObj.counts.len > 0:
        challenges.add(chObj)
  if not inChallenges and hasPendingShape and pendingCount > 0:
    while pendingCount < 3:
      pendingLines[pendingCount] = "..."
      inc pendingCount
    addShapeFromLines(nextShapeId, pendingLines)

proc resetGrid(grid: var BitGrid, width: int, height: int) =
  let wpr = (width + 63) shr 6
  let needed = height * wpr
  grid.width = width
  grid.height = height
  grid.wordsPerRow = wpr
  if grid.cells.len < needed:
    grid.cells.setLen(needed)
  for idx in 0..<needed:
    grid.cells[idx] = 0'u64

proc canPlace(grid: BitGrid, gx: int, gy: int, orient: Orientation): bool {.inline.} =
  if gx < 0 or gy < 0 or gx + orient.trimW > grid.width or gy + orient.trimH > grid.height:
    return false
  let wordIdx = gx shr 6
  let bitOff = gx and 63
  let wpr = grid.wordsPerRow
  if bitOff <= 61:
    for row in 0..<orient.trimH:
      let mask = uint64(orient.rowMask[row]) shl bitOff
      if (grid.cells[(gy + row) * wpr + wordIdx] and mask) != 0'u64:
        return false
  else:
    let shiftRight = 64 - bitOff
    for row in 0..<orient.trimH:
      let m = uint64(orient.rowMask[row])
      let baseIdx = (gy + row) * wpr + wordIdx
      if (grid.cells[baseIdx] and (m shl bitOff)) != 0'u64:
        return false
      if (m shr shiftRight) != 0'u64:
        if (grid.cells[baseIdx + 1] and (m shr shiftRight)) != 0'u64:
          return false
  return true

proc placeOnGrid(grid: var BitGrid, gx: int, gy: int, orient: Orientation) {.inline.} =
  let wordIdx = gx shr 6
  let bitOff = gx and 63
  let wpr = grid.wordsPerRow
  if bitOff <= 61:
    for row in 0..<orient.trimH:
      let baseIdx = (gy + row) * wpr + wordIdx
      grid.cells[baseIdx] = grid.cells[baseIdx] or (uint64(orient.rowMask[row]) shl bitOff)
  else:
    let shiftRight = 64 - bitOff
    for row in 0..<orient.trimH:
      let m = uint64(orient.rowMask[row])
      let baseIdx = (gy + row) * wpr + wordIdx
      grid.cells[baseIdx] = grid.cells[baseIdx] or (m shl bitOff)
      if (m shr shiftRight) != 0'u64:
        grid.cells[baseIdx + 1] = grid.cells[baseIdx + 1] or (m shr shiftRight)

proc unplaceFromGrid(grid: var BitGrid, gx: int, gy: int, orient: Orientation) {.inline.} =
  let wordIdx = gx shr 6
  let bitOff = gx and 63
  let wpr = grid.wordsPerRow
  if bitOff <= 61:
    for row in 0..<orient.trimH:
      let baseIdx = (gy + row) * wpr + wordIdx
      grid.cells[baseIdx] = grid.cells[baseIdx] and (not (uint64(orient.rowMask[row]) shl bitOff))
  else:
    let shiftRight = 64 - bitOff
    for row in 0..<orient.trimH:
      let m = uint64(orient.rowMask[row])
      let baseIdx = (gy + row) * wpr + wordIdx
      grid.cells[baseIdx] = grid.cells[baseIdx] and (not (m shl bitOff))
      if (m shr shiftRight) != 0'u64:
        grid.cells[baseIdx + 1] = grid.cells[baseIdx + 1] and (not (m shr shiftRight))

proc isOccupied(grid: BitGrid, col: int, row: int): bool {.inline.} =
  if col < 0 or row < 0 or col >= grid.width or row >= grid.height:
    return true
  let wordIdx = col shr 6
  let bitOff = col and 63
  return ((grid.cells[row * grid.wordsPerRow + wordIdx] shr bitOff) and 1'u64) != 0'u64

proc setCell(grid: var BitGrid, col: int, row: int) {.inline.} =
  let wordIdx = col shr 6
  let bitOff = col and 63
  let idx = row * grid.wordsPerRow + wordIdx
  grid.cells[idx] = grid.cells[idx] or (1'u64 shl bitOff)

proc scoreCandidate(grid: BitGrid, gx: int, gy: int, orient: Orientation,
                    remRatio: int, mode: int, shapeIdx: int, prevShapeIdx: int): int {.inline.} =
  var contact = 0
  var pocketPen = 0
  let w = grid.width
  for row in 0..<orient.trimH:
    let rm = orient.rowMask[row]
    let py = gy + row
    for col in 0..<orient.trimW:
      if ((rm shr col) and 1'u8) != 0'u8:
        let px = gx + col
        for dir in 0..3:
          let nx = px + dx4[dir]
          let ny = py + dy4[dir]
          if ny < 0 or nx < 0 or nx >= w or ny >= grid.height:
            inc contact
          elif isOccupied(grid, nx, ny):
            inc contact
          elif dir < 2:
            var occN = 1
            if isOccupied(grid, nx + dx4[dir], ny): inc occN
            if isOccupied(grid, nx, ny - 1): inc occN
            if isOccupied(grid, nx, ny + 1): inc occN
            if occN == 4:
              inc pocketPen, 3
            elif occN == 3:
              inc pocketPen
        if row == orient.trimH - 1 and py + 1 < grid.height and not isOccupied(grid, px, py + 1):
          var occN = 1
          if isOccupied(grid, px - 1, py + 1): inc occN
          if isOccupied(grid, px + 1, py + 1): inc occN
          if isOccupied(grid, px, py + 2): inc occN
          if occN == 4:
            inc pocketPen, 3
          elif occN == 3:
            inc pocketPen
  let contactUnit = contact * 16 - pocketPen * 12
  case mode
  of 0:
    return contactUnit * 4 + (remRatio shr 3) - orient.trimH * 6
  of 1:
    return contactUnit * 5 - orient.trimH * 8 + orient.area * 6
  of 2:
    return contactUnit * 3 + (remRatio shr 1) + orient.area * 10
  of 3:
    return contactUnit * 3 - orient.trimH * 28 + (remRatio shr 4)
  else:
    let sameBonus = if shapeIdx == prevShapeIdx: 40 else: 0
    return contactUnit * 4 + sameBonus - orient.trimH * 8 + (remRatio shr 4)

proc computeExactBBox(items: seq[Placement], count: int, outW: var int, outH: var int,
                      minX: var int, minY: var int, maxX: var int, maxY: var int): int =
  minX = 1_000_000_000
  minY = 1_000_000_000
  maxX = -1_000_000_000
  maxY = -1_000_000_000
  for idx in 0..<count:
    let p = items[idx]
    let sh = shapes[p.shapeIdx]
    if sh.area == 0:
      continue
    var orientIdx = 0
    for oi in 0..<sh.orients.len:
      if sh.orients[oi].transId == p.transId:
        orientIdx = oi
        break
    let o = sh.orients[orientIdx]
    let lx = p.posX + o.minC
    let rx = lx + o.trimW - 1
    let ty = p.posY + o.minR
    let by = ty + o.trimH - 1
    if lx < minX: minX = lx
    if rx > maxX: maxX = rx
    if ty < minY: minY = ty
    if by > maxY: maxY = by
  if maxX < minX:
    outW = 0
    outH = 0
    return 0
  outW = maxX - minX + 1
  outH = maxY - minY + 1
  return outW * outH

proc tryFirstEmptyGreedy(targetW: int, maxH: int, mode: int, totalNonEmpty: int,
                         totalArea: int, bestAreaLimit: int, res: var PackingResult): bool =
  resetGrid(workGrid, targetW, maxH)
  activeList.setLen(0)
  for idx in 0..<initCounts.len:
    remCounts[idx] = initCounts[idx]
    if initCounts[idx] > 0:
      activePos[idx] = activeList.len
      activeList.add(idx)
    else:
      activePos[idx] = -1
  if trialItems.len < totalNonEmpty:
    trialItems.setLen(totalNonEmpty)
  var placed = 0
  var curY = 0
  var curWord = 0
  let wpr = workGrid.wordsPerRow
  var realMinX = targetW
  var realMaxX = -1
  var realMinY = maxH
  var realMaxY = -1
  var prevShapeIdx = -1
  var skippedCells = 0
  let holeSlack = targetW * 2 + 24
  let maxAllowedHoles = if bestAreaLimit < 1_000_000_000: bestAreaLimit - totalArea + holeSlack else: 1_000_000_000
  while placed < totalNonEmpty:
    var foundEmpty = false
    var x0 = 0
    var y0 = 0
    while curY < maxH:
      let rowBase = curY * wpr
      while curWord < wpr:
        let inv = not workGrid.cells[rowBase + curWord]
        if inv != 0'u64:
          let col = (curWord shl 6) + int(ctz64(inv))
          if col < targetW:
            x0 = col
            y0 = curY
            foundEmpty = true
            break
        inc curWord
      if foundEmpty:
        break
      inc curY
      curWord = 0
    if not foundEmpty:
      return false
    if bestAreaLimit < 1_000_000_000:
      if skippedCells > maxAllowedHoles:
        return false
      if realMaxX >= realMinX and realMaxY >= realMinY:
        let curW = realMaxX - realMinX + 1
        let curH = realMaxY - realMinY + 1
        if curW * curH >= bestAreaLimit:
          return false
    var bestScore = -1_000_000_000
    var bestShape = -1
    var bestOrient = -1
    var bestGx = 0
    var bestGy = 0
    for ai in 0..<activeList.len:
      let shIdx = activeList[ai]
      let remRatio = (remCounts[shIdx] shl 10) div initCounts[shIdx]
      let orients = shapes[shIdx].orients
      for oi in 0..<orients.len:
        let orient = orients[oi]
        let gx = x0 - orient.firstCol
        let gy = y0
        if canPlace(workGrid, gx, gy, orient):
          let sc = scoreCandidate(workGrid, gx, gy, orient, remRatio, mode, shIdx, prevShapeIdx)
          if sc > bestScore:
            bestScore = sc
            bestShape = shIdx
            bestOrient = oi
            bestGx = gx
            bestGy = gy
    if bestShape < 0:
      setCell(workGrid, x0, y0)
      inc skippedCells
      continue
    let chosen = shapes[bestShape].orients[bestOrient]
    placeOnGrid(workGrid, bestGx, bestGy, chosen)
    trialItems[placed] = Placement(
      shapeIdx: bestShape,
      transId: chosen.transId,
      posX: bestGx - chosen.minC,
      posY: bestGy - chosen.minR
    )
    inc placed
    prevShapeIdx = bestShape
    if bestGx < realMinX: realMinX = bestGx
    if bestGx + chosen.trimW - 1 > realMaxX: realMaxX = bestGx + chosen.trimW - 1
    if bestGy < realMinY: realMinY = bestGy
    if bestGy + chosen.trimH - 1 > realMaxY: realMaxY = bestGy + chosen.trimH - 1
    dec remCounts[bestShape]
    if remCounts[bestShape] == 0:
      let posInActive = activePos[bestShape]
      let lastIdx = activeList.len - 1
      let moved = activeList[lastIdx]
      activeList[posInActive] = moved
      activePos[moved] = posInActive
      activeList.setLen(lastIdx)
      activePos[bestShape] = -1
  let bw = realMaxX - realMinX + 1
  let bh = realMaxY - realMinY + 1
  let area = bw * bh
  if area < bestAreaLimit:
    res.valid = true
    res.area = area
    res.width = bw
    res.height = bh
    bestItemsScratch.setLen(totalNonEmpty)
    for idx in 0..<totalNonEmpty:
      bestItemsScratch[idx] = trialItems[idx]
    return true
  return false

proc trySingleExact(shapeIdx: int, res: var PackingResult) =
  let o = shapes[shapeIdx].orients[0]
  res.valid = true
  res.width = o.trimW
  res.height = o.trimH
  res.area = o.trimW * o.trimH
  bestItemsScratch.setLen(1)
  bestItemsScratch[0] = Placement(shapeIdx: shapeIdx, transId: o.transId, posX: -o.minC, posY: -o.minR)

proc tryPairExact(shapeA: int, shapeB: int, res: var PackingResult) =
  let oa = shapes[shapeA].orients[0]
  let orientsB = shapes[shapeB].orients
  var bestArea = 1_000_000_000
  var bestSpan = 1_000_000_000
  var bestW = 0
  var bestH = 0
  var bestOb = 0
  var bestDx = 0
  var bestDy = 0
  for obIdx in 0..<orientsB.len:
    let ob = orientsB[obIdx]
    for dy in -ob.trimH..oa.trimH:
      for dx in -ob.trimW..oa.trimW:
        if not orientsOverlap(oa, 0, 0, ob, dx, dy):
          let minX = min(0, dx)
          let maxX = max(oa.trimW - 1, dx + ob.trimW - 1)
          let minY = min(0, dy)
          let maxY = max(oa.trimH - 1, dy + ob.trimH - 1)
          let w = maxX - minX + 1
          let h = maxY - minY + 1
          let area = w * h
          let span = w + h
          if area < bestArea or (area == bestArea and span < bestSpan):
            bestArea = area
            bestSpan = span
            bestW = w
            bestH = h
            bestOb = obIdx
            bestDx = dx
            bestDy = dy
  if bestArea < res.area:
    let ob = orientsB[bestOb]
    res.valid = true
    res.area = bestArea
    res.width = bestW
    res.height = bestH
    bestItemsScratch.setLen(2)
    bestItemsScratch[0] = Placement(shapeIdx: shapeA, transId: oa.transId, posX: -oa.minC, posY: -oa.minR)
    bestItemsScratch[1] = Placement(shapeIdx: shapeB, transId: ob.transId, posX: bestDx - ob.minC, posY: bestDy - ob.minR)

proc trySmallClusterGreedy(totalNonEmpty: int, orderMode: int, res: var PackingResult) =
  let gridDim = 64
  let origin = 28
  resetGrid(workGrid, gridDim, gridDim)
  for idx in 0..<initCounts.len:
    remCounts[idx] = initCounts[idx]
  if trialItems.len < totalNonEmpty:
    trialItems.setLen(totalNonEmpty)
  var placed = 0
  var firstShape = -1
  for idx in 0..<initCounts.len:
    if remCounts[idx] > 0:
      if firstShape < 0:
        firstShape = idx
      elif orderMode == 0 and shapes[idx].area > shapes[firstShape].area:
        firstShape = idx
      elif orderMode == 1 and shapes[idx].area < shapes[firstShape].area:
        firstShape = idx
      elif orderMode == 2 and remCounts[idx] > remCounts[firstShape]:
        firstShape = idx
  let o0 = shapes[firstShape].orients[0]
  placeOnGrid(workGrid, origin, origin, o0)
  trialItems[0] = Placement(shapeIdx: firstShape, transId: o0.transId, posX: origin - o0.minC, posY: origin - o0.minR)
  dec remCounts[firstShape]
  var minX = origin
  var maxX = origin + o0.trimW - 1
  var minY = origin
  var maxY = origin + o0.trimH - 1
  inc placed
  while placed < totalNonEmpty:
    var bestArea = 1_000_000_000
    var bestSpan = 1_000_000_000
    var bestContact = -1
    var bestTie = -1_000_000_000
    var bestShape = -1
    var bestOrient = -1
    var bestGx = 0
    var bestGy = 0
    for shIdx in 0..<initCounts.len:
      if remCounts[shIdx] <= 0:
        continue
      let orients = shapes[shIdx].orients
      let tieVal =
        if orderMode == 0: shapes[shIdx].area
        elif orderMode == 1: -shapes[shIdx].area
        else: remCounts[shIdx]
      for oi in 0..<orients.len:
        let o = orients[oi]
        let yStart = max(0, minY - o.trimH)
        let yEnd = min(gridDim - o.trimH, maxY + 1)
        let xStart = max(0, minX - o.trimW)
        let xEnd = min(gridDim - o.trimW, maxX + 1)
        for gy in yStart..yEnd:
          let nMinY = min(minY, gy)
          let nMaxY = max(maxY, gy + o.trimH - 1)
          let nh = nMaxY - nMinY + 1
          for gx in xStart..xEnd:
            let nMinX = min(minX, gx)
            let nMaxX = max(maxX, gx + o.trimW - 1)
            let nw = nMaxX - nMinX + 1
            let nArea = nw * nh
            if nArea > bestArea:
              continue
            let nSpan = nw + nh
            if nArea == bestArea and nSpan > bestSpan:
              continue
            if not canPlace(workGrid, gx, gy, o):
              continue
            var contact = 0
            for row in 0..<o.trimH:
              let rm = o.rowMask[row]
              for col in 0..<o.trimW:
                if ((rm shr col) and 1'u8) != 0'u8:
                  let px = gx + col
                  let py = gy + row
                  if px > 0 and ((workGrid.cells[py] shr (px - 1)) and 1'u64) != 0'u64: inc contact
                  if px + 1 < gridDim and ((workGrid.cells[py] shr (px + 1)) and 1'u64) != 0'u64: inc contact
                  if py > 0 and ((workGrid.cells[py - 1] shr px) and 1'u64) != 0'u64: inc contact
                  if py + 1 < gridDim and ((workGrid.cells[py + 1] shr px) and 1'u64) != 0'u64: inc contact
            if nArea < bestArea or nSpan < bestSpan or contact > bestContact or
               (contact == bestContact and tieVal > bestTie):
              bestArea = nArea
              bestSpan = nSpan
              bestContact = contact
              bestTie = tieVal
              bestShape = shIdx
              bestOrient = oi
              bestGx = gx
              bestGy = gy
    if bestShape < 0:
      return
    let chosen = shapes[bestShape].orients[bestOrient]
    placeOnGrid(workGrid, bestGx, bestGy, chosen)
    trialItems[placed] = Placement(
      shapeIdx: bestShape,
      transId: chosen.transId,
      posX: bestGx - chosen.minC,
      posY: bestGy - chosen.minR
    )
    inc placed
    dec remCounts[bestShape]
    if bestGx < minX: minX = bestGx
    if bestGx + chosen.trimW - 1 > maxX: maxX = bestGx + chosen.trimW - 1
    if bestGy < minY: minY = bestGy
    if bestGy + chosen.trimH - 1 > maxY: maxY = bestGy + chosen.trimH - 1
  let bw = maxX - minX + 1
  let bh = maxY - minY + 1
  let area = bw * bh
  if area < res.area:
    res.valid = true
    res.area = area
    res.width = bw
    res.height = bh
    bestItemsScratch.setLen(totalNonEmpty)
    for idx in 0..<totalNonEmpty:
      bestItemsScratch[idx] = trialItems[idx]

proc tryTripleExact(shapeList: seq[int], res: var PackingResult) =
  let s0 = shapeList[0]
  let s1 = shapeList[1]
  let s2 = shapeList[2]
  let o0 = shapes[s0].orients[0]
  let gridDim = 24
  let origin = 10
  resetGrid(workGrid, gridDim, gridDim)
  placeOnGrid(workGrid, origin, origin, o0)
  for o1Idx in 0..<shapes[s1].orients.len:
    let o1 = shapes[s1].orients[o1Idx]
    for dy1 in -o1.trimH..o0.trimH:
      for dx1 in -o1.trimW..o0.trimW:
        let gx1 = origin + dx1
        let gy1 = origin + dy1
        if not canPlace(workGrid, gx1, gy1, o1):
          continue
        let minX1 = min(origin, gx1)
        let maxX1 = max(origin + o0.trimW - 1, gx1 + o1.trimW - 1)
        let minY1 = min(origin, gy1)
        let maxY1 = max(origin + o0.trimH - 1, gy1 + o1.trimH - 1)
        let area1 = (maxX1 - minX1 + 1) * (maxY1 - minY1 + 1)
        if area1 >= res.area:
          continue
        placeOnGrid(workGrid, gx1, gy1, o1)
        for o2Idx in 0..<shapes[s2].orients.len:
          let o2 = shapes[s2].orients[o2Idx]
          for gy2 in (minY1 - o2.trimH)..(maxY1 + 1):
            let nMinY = min(minY1, gy2)
            let nMaxY = max(maxY1, gy2 + o2.trimH - 1)
            let nh = nMaxY - nMinY + 1
            for gx2 in (minX1 - o2.trimW)..(maxX1 + 1):
              let nMinX = min(minX1, gx2)
              let nMaxX = max(maxX1, gx2 + o2.trimW - 1)
              let nw = nMaxX - nMinX + 1
              let area2 = nw * nh
              if area2 >= res.area:
                continue
              if canPlace(workGrid, gx2, gy2, o2):
                res.valid = true
                res.area = area2
                res.width = nw
                res.height = nh
                bestItemsScratch.setLen(3)
                bestItemsScratch[0] = Placement(shapeIdx: s0, transId: o0.transId, posX: origin - o0.minC, posY: origin - o0.minR)
                bestItemsScratch[1] = Placement(shapeIdx: s1, transId: o1.transId, posX: gx1 - o1.minC, posY: gy1 - o1.minR)
                bestItemsScratch[2] = Placement(shapeIdx: s2, transId: o2.transId, posX: gx2 - o2.minC, posY: gy2 - o2.minR)
        unplaceFromGrid(workGrid, gx1, gy1, o1)

proc trySingleShapeLattice(shapeIdx: int, count: int, res: var PackingResult) =
  let sh = shapes[shapeIdx]
  if not sh.lattice.valid or count <= 0:
    return
  let lat = sh.lattice
  let oa = sh.orients[lat.orientA]
  let ob = sh.orients[lat.orientB]
  let numUnits = if lat.isPair: (count + 1) div 2 else: count
  let unitArea = float(lat.periodX * lat.periodY)
  let idealCols = max(1, int(sqrt(float(numUnits) * float(lat.periodY) / float(lat.periodX))))
  let maxTry = if count > 1000: 5 else: 9
  let startCols = max(1, idealCols - (maxTry div 2))
  let endCols = min(numUnits, startCols + maxTry)
  if unitArea <= 0.0:
    return
  for cols in startCols..endCols:
    let rows = (numUnits + cols - 1) div cols
    var minX = 1_000_000_000
    var maxX = -1_000_000_000
    var minY = 1_000_000_000
    var maxY = -1_000_000_000
    var placed = 0
    for r in 0..<rows:
      if placed >= count:
        break
      let baseY = r * lat.periodY
      let rowShift = r * lat.shiftX
      let cStart = if lat.shiftX > 0: -(rowShift div lat.periodX) else: 0
      for c in cStart..<(cStart + cols):
        if placed >= count:
          break
        let baseX = c * lat.periodX + rowShift
        if baseX < minX: minX = baseX
        if baseX + oa.trimW - 1 > maxX: maxX = baseX + oa.trimW - 1
        if baseY < minY: minY = baseY
        if baseY + oa.trimH - 1 > maxY: maxY = baseY + oa.trimH - 1
        inc placed
        if lat.isPair and placed < count:
          let bx = baseX + lat.dxB
          let by = baseY + lat.dyB
          if bx < minX: minX = bx
          if bx + ob.trimW - 1 > maxX: maxX = bx + ob.trimW - 1
          if by < minY: minY = by
          if by + ob.trimH - 1 > maxY: maxY = by + ob.trimH - 1
          inc placed
    let bw = maxX - minX + 1
    let bh = maxY - minY + 1
    let area = bw * bh
    if area < res.area:
      res.valid = true
      res.area = area
      res.width = bw
      res.height = bh
      bestItemsScratch.setLen(count)
      var idx = 0
      for r in 0..<rows:
        if idx >= count:
          break
        let baseY = r * lat.periodY
        let rowShift = r * lat.shiftX
        let cStart = if lat.shiftX > 0: -(rowShift div lat.periodX) else: 0
        for c in cStart..<(cStart + cols):
          if idx >= count:
            break
          let baseX = c * lat.periodX + rowShift
          bestItemsScratch[idx] = Placement(shapeIdx: shapeIdx, transId: oa.transId, posX: baseX - oa.minC, posY: baseY - oa.minR)
          inc idx
          if lat.isPair and idx < count:
            let bx = baseX + lat.dxB
            let by = baseY + lat.dyB
            bestItemsScratch[idx] = Placement(shapeIdx: shapeIdx, transId: ob.transId, posX: bx - ob.minC, posY: by - ob.minR)
            inc idx

proc tryLatticeMultiStrip(totalNonEmpty: int, targetW: int, res: var PackingResult) =
  var curY = 0
  var realMinX = 1_000_000_000
  var realMaxX = -1_000_000_000
  var realMinY = 1_000_000_000
  var realMaxY = -1_000_000_000
  if trialItems.len < totalNonEmpty:
    trialItems.setLen(totalNonEmpty)
  var placed = 0
  for shIdx in 0..<initCounts.len:
    let cnt = initCounts[shIdx]
    if cnt <= 0:
      continue
    let sh = shapes[shIdx]
    if sh.lattice.valid and sh.lattice.shiftX == 0 and sh.lattice.periodX <= targetW:
      let lat = sh.lattice
      let oa = sh.orients[lat.orientA]
      let ob = sh.orients[lat.orientB]
      let unitsPerRow = max(1, (targetW - (lat.blockW - lat.periodX)) div lat.periodX)
      let totalUnits = if lat.isPair: (cnt + 1) div 2 else: cnt
      let rows = (totalUnits + unitsPerRow - 1) div unitsPerRow
      let yOffset = if lat.isPair and lat.dyB < 0: -lat.dyB else: 0
      var rem = cnt
      var maxRowY = curY
      for r in 0..<rows:
        if rem <= 0:
          break
        let baseY = curY + yOffset + r * lat.periodY
        for c in 0..<unitsPerRow:
          if rem <= 0:
            break
          let baseX = c * lat.periodX
          trialItems[placed] = Placement(shapeIdx: shIdx, transId: oa.transId, posX: baseX - oa.minC, posY: baseY - oa.minR)
          inc placed
          dec rem
          if baseX < realMinX: realMinX = baseX
          if baseX + oa.trimW - 1 > realMaxX: realMaxX = baseX + oa.trimW - 1
          if baseY < realMinY: realMinY = baseY
          if baseY + oa.trimH - 1 > realMaxY: realMaxY = baseY + oa.trimH - 1
          if baseY + oa.trimH > maxRowY: maxRowY = baseY + oa.trimH
          if lat.isPair and rem > 0:
            let bx = baseX + lat.dxB
            let by = baseY + lat.dyB
            trialItems[placed] = Placement(shapeIdx: shIdx, transId: ob.transId, posX: bx - ob.minC, posY: by - ob.minR)
            inc placed
            dec rem
            if bx < realMinX: realMinX = bx
            if bx + ob.trimW - 1 > realMaxX: realMaxX = bx + ob.trimW - 1
            if by < realMinY: realMinY = by
            if by + ob.trimH - 1 > realMaxY: realMaxY = by + ob.trimH - 1
            if by + ob.trimH > maxRowY: maxRowY = by + ob.trimH
      curY = maxRowY
    else:
      let oa = sh.orients[0]
      let cols = max(1, targetW div oa.trimW)
      var col = 0
      var rowY = curY
      for k in 0..<cnt:
        let baseX = col * oa.trimW
        trialItems[placed] = Placement(shapeIdx: shIdx, transId: oa.transId, posX: baseX - oa.minC, posY: rowY - oa.minR)
        inc placed
        if baseX < realMinX: realMinX = baseX
        if baseX + oa.trimW - 1 > realMaxX: realMaxX = baseX + oa.trimW - 1
        if rowY < realMinY: realMinY = rowY
        if rowY + oa.trimH - 1 > realMaxY: realMaxY = rowY + oa.trimH - 1
        inc col
        if col >= cols:
          col = 0
          inc rowY, oa.trimH
      curY = if col > 0: rowY + oa.trimH else: rowY
  let bw = realMaxX - realMinX + 1
  let bh = realMaxY - realMinY + 1
  let area = bw * bh
  if area < res.area:
    res.valid = true
    res.area = area
    res.width = bw
    res.height = bh
    bestItemsScratch.setLen(totalNonEmpty)
    for idx in 0..<totalNonEmpty:
      bestItemsScratch[idx] = trialItems[idx]

proc tryPeelBorder(totalNonEmpty: int, axis: int, res: var PackingResult): bool =
  var bw, bh, minX, minY, maxX, maxY: int
  let curArea = computeExactBBox(bestItemsScratch, totalNonEmpty, bw, bh, minX, minY, maxX, maxY)
  if curArea == 0:
    return false
  let targetW = if axis == 0: bw - 1 else: bw
  let targetH = if axis == 1: bh - 1 else: bh
  if targetW <= 0 or targetH <= 0 or targetW * targetH >= curArea:
    return false
  peeledList.setLen(0)
  peelItems.setLen(totalNonEmpty)
  resetGrid(peelGrid, targetW, targetH)
  for idx in 0..<totalNonEmpty:
    let p = bestItemsScratch[idx]
    let sh = shapes[p.shapeIdx]
    var orientIdx = 0
    for oi in 0..<sh.orients.len:
      if sh.orients[oi].transId == p.transId:
        orientIdx = oi
        break
    let o = sh.orients[orientIdx]
    let gx = p.posX + o.minC - minX
    let gy = p.posY + o.minR - minY
    let touchesBorder = (axis == 0 and gx + o.trimW - 1 >= targetW) or (axis == 1 and gy + o.trimH - 1 >= targetH)
    if touchesBorder:
      peeledList.add(idx)
    else:
      placeOnGrid(peelGrid, gx, gy, o)
      peelItems[idx] = p
  if peeledList.len == 0 or peeledList.len > 24:
    return false
  peeledOrder.setLen(peeledList.len)
  for i in 0..<peeledList.len:
    peeledOrder[i] = peeledList[i]
  for i in 1..<peeledOrder.len:
    let key = peeledOrder[i]
    let keyArea = shapes[bestItemsScratch[key].shapeIdx].area
    var j = i - 1
    while j >= 0 and shapes[bestItemsScratch[peeledOrder[j]].shapeIdx].area < keyArea:
      peeledOrder[j + 1] = peeledOrder[j]
      dec j
    peeledOrder[j + 1] = key
  for k in 0..<peeledOrder.len:
    let itemIdx = peeledOrder[k]
    let shIdx = bestItemsScratch[itemIdx].shapeIdx
    let orients = shapes[shIdx].orients
    var fitted = false
    for gy in 0..<targetH:
      if fitted:
        break
      let rowBase = gy * peelGrid.wordsPerRow
      var rowHasEmpty = false
      for wi in 0..<peelGrid.wordsPerRow:
        if (not peelGrid.cells[rowBase + wi]) != 0'u64:
          rowHasEmpty = true
          break
      if not rowHasEmpty:
        continue
      for gx in 0..<targetW:
        if fitted:
          break
        if isOccupied(peelGrid, gx, gy):
          continue
        for oi in 0..<orients.len:
          let o = orients[oi]
          let ax = gx - o.firstCol
          if canPlace(peelGrid, ax, gy, o):
            placeOnGrid(peelGrid, ax, gy, o)
            peelItems[itemIdx] = Placement(
              shapeIdx: shIdx,
              transId: o.transId,
              posX: ax + minX - o.minC,
              posY: gy + minY - o.minR
            )
            fitted = true
            break
    if not fitted:
      return false
  var nw, nh, nminX, nminY, nmaxX, nmaxY: int
  let newArea = computeExactBBox(peelItems, totalNonEmpty, nw, nh, nminX, nminY, nmaxX, nmaxY)
  if newArea < res.area:
    res.area = newArea
    res.width = nw
    res.height = nh
    for idx in 0..<totalNonEmpty:
      bestItemsScratch[idx] = peelItems[idx]
    return true
  return false

proc solveChallenge(ch: Challenge, budgetScale: int) =
  initCounts.setLen(shapes.len)
  remCounts.setLen(shapes.len)
  activePos.setLen(shapes.len)
  var totalNonEmpty = 0
  var totalArea = 0
  var activeTypes = 0
  var activeOrients = 0
  var singleShapeIdx = -1
  var maxTrimW = 1
  for idx in 0..<shapes.len:
    let cnt = if idx < ch.counts.len: ch.counts[idx] else: 0
    if shapes[idx].area > 0 and cnt > 0:
      initCounts[idx] = cnt
      inc totalNonEmpty, cnt
      inc totalArea, cnt * shapes[idx].area
      inc activeTypes
      inc activeOrients, shapes[idx].orients.len
      singleShapeIdx = idx
      for oi in 0..<shapes[idx].orients.len:
        if shapes[idx].orients[oi].trimW > maxTrimW:
          maxTrimW = shapes[idx].orients[oi].trimW
    else:
      initCounts[idx] = 0
  if totalNonEmpty == 0:
    for idx in 0..<shapes.len:
      let cnt = if idx < ch.counts.len: ch.counts[idx] else: 0
      if shapes[idx].area == 0 and cnt > 0:
        for k in 0..<cnt:
          appendPlacementLine(shapes[idx].id, 0, 0, 0)
    return
  var res: PackingResult
  res.valid = false
  res.area = 1_000_000_000
  bestItemsScratch.setLen(0)
  if totalNonEmpty == 1:
    trySingleExact(singleShapeIdx, res)
  elif totalNonEmpty == 2:
    var pairShapes: seq[int] = @[]
    for idx in 0..<shapes.len:
      for k in 0..<initCounts[idx]:
        pairShapes.add(idx)
    tryPairExact(pairShapes[0], pairShapes[1], res)
  elif totalNonEmpty == 3:
    var tripleShapes: seq[int] = @[]
    for idx in 0..<shapes.len:
      for k in 0..<initCounts[idx]:
        tripleShapes.add(idx)
    tryTripleExact(tripleShapes, res)
  else:
    if activeTypes == 1:
      trySingleShapeLattice(singleShapeIdx, totalNonEmpty, res)
    let baseW = max(maxTrimW, int(sqrt(float(totalArea))))
    if totalNonEmpty <= 16 and budgetScale >= 2:
      trySmallClusterGreedy(totalNonEmpty, 0, res)
      trySmallClusterGreedy(totalNonEmpty, 1, res)
      trySmallClusterGreedy(totalNonEmpty, 2, res)
    if totalNonEmpty >= 6:
      let stripWidths =
        if budgetScale >= 3: [baseW, baseW + max(2, baseW div 10), max(maxTrimW, baseW - max(1, baseW div 12))]
        elif budgetScale == 2: [baseW, baseW + max(2, baseW div 10), baseW + max(4, baseW div 5)]
        else: [baseW, baseW + max(2, baseW div 10), baseW + max(4, baseW div 5)]
      for sw in stripWidths:
        if sw >= maxTrimW:
          tryLatticeMultiStrip(totalNonEmpty, sw, res)
    var widths: seq[int] = @[]
    var modeCount = 2
    if budgetScale >= 3 and totalNonEmpty <= 60 and activeOrients <= 48:
      modeCount = 5
      let lo = max(maxTrimW, baseW - 2)
      let hi = max(lo, baseW + max(8, baseW div 2))
      for w in lo..hi:
        widths.add(w)
    elif budgetScale >= 2 and totalNonEmpty <= 400:
      if activeOrients > 48:
        modeCount = 2
        let step = max(1, baseW div 8)
        let w0 = max(maxTrimW, baseW)
        for k in 0..2:
          widths.add(w0 + k * step)
      else:
        modeCount = 4
        let step = max(1, baseW div 10)
        let w0 = max(maxTrimW, baseW)
        for k in 0..4:
          widths.add(w0 + k * step)
        if baseW - 1 >= maxTrimW:
          widths.add(baseW - 1)
    elif budgetScale >= 1 and totalNonEmpty <= 4000:
      modeCount = 2
      let step = max(1, baseW div 12)
      let w0 = max(maxTrimW, baseW + max(0, baseW div 20))
      for k in 0..3:
        widths.add(w0 + k * step)
    else:
      modeCount = 1
      widths.add(max(maxTrimW, baseW + max(1, baseW div 12)))
      widths.add(max(maxTrimW, baseW + max(2, baseW div 6)))
    if budgetScale >= 2 and activeTypes == 1 and shapes[singleShapeIdx].lattice.valid:
      let px = shapes[singleShapeIdx].lattice.periodX
      if px >= 1:
        let aligned = max(maxTrimW, ((baseW + px - 1) div px) * px)
        var foundAligned = false
        for w in widths:
          if w == aligned:
            foundAligned = true
            break
        if not foundAligned:
          widths.add(aligned)
    for w in widths:
      let estH = max(3 * ((totalNonEmpty + max(1, w div 3) - 1) div max(1, w div 3)) + 8,
                     (totalArea * 2) div max(1, w) + 24)
      for m in 0..<modeCount:
        if totalNonEmpty > 200 and m >= 2 and w != widths[0]:
          continue
        discard tryFirstEmptyGreedy(w, estH, m, totalNonEmpty, totalArea, res.area, res)
    if not res.valid:
      tryLatticeMultiStrip(totalNonEmpty, max(maxTrimW, baseW), res)
    if res.valid and totalNonEmpty <= 250 and res.area <= 20000 and budgetScale >= 2 and activeOrients <= 48:
      var iter = 0
      while iter < 6:
        let shrunkX = tryPeelBorder(totalNonEmpty, 0, res)
        let shrunkY = tryPeelBorder(totalNonEmpty, 1, res)
        if not shrunkX and not shrunkY:
          break
        inc iter
  var minPX = 1_000_000_000
  var minPY = 1_000_000_000
  for idx in 0..<totalNonEmpty:
    let p = bestItemsScratch[idx]
    if p.posX < minPX: minPX = p.posX
    if p.posY < minPY: minPY = p.posY
  let shiftX = -minPX
  let shiftY = -minPY
  for idx in 0..<totalNonEmpty:
    let p = bestItemsScratch[idx]
    appendPlacementLine(shapes[p.shapeIdx].id, p.transId, p.posX + shiftX, p.posY + shiftY)
  for idx in 0..<shapes.len:
    let cnt = if idx < ch.counts.len: ch.counts[idx] else: 0
    if shapes[idx].area == 0 and cnt > 0:
      for k in 0..<cnt:
        appendPlacementLine(shapes[idx].id, 0, 0, 0)

proc main() =
  readAllStdin()
  parseInput()
  outBuf = newStringOfCap(writeFlushCap + 256)
  var sumWork = 0
  for ch in challenges:
    var activeOri = 0
    for idx in 0..<shapes.len:
      if idx < ch.counts.len and ch.counts[idx] > 0 and shapes[idx].area > 0:
        inc activeOri, shapes[idx].orients.len
    inc sumWork, ch.totalShapes * max(1, activeOri)
  let budgetScale =
    if sumWork <= 60000: 3
    elif sumWork <= 350000: 2
    elif sumWork <= 1800000: 1
    else: 0
  for idx in 0..<challenges.len:
    solveChallenge(challenges[idx], budgetScale)
    appendChar('\n')
  flushOut()

main()
{.pop.}
