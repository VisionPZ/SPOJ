{.push checks: off.}
{.passC: "-O3".}

const
  alphabetSize = 26
  asciiLowerA = 97
  asciiSpace = 32
  emptyColor = 255'u8
  flushBlockBytes = 1 shl 18
  maxCanvasSide = 920
  canvasOrigin = 440
  maxSoftArea = 8000
  baseRngSeed = 0x9E3779B97F4A7C15'u64

type
  CheckCell = object
    rowOff: int16
    colOff: int16
    color: uint8

  Rotation = object
    rows: int
    cols: int
    cells: seq[uint8]
    checks: seq[CheckCell]

  Theme = object
    area: int
    maxSide: int
    minSide: int
    rots: seq[Rotation]
    freq: array[alphabetSize, int16]

  Placement = object
    rotIdx: int
    row: int
    col: int

  Solution = object
    rows: int
    cols: int
    area: int
    grid: seq[uint8]
    places: seq[Placement]
    hasPlaces: bool

var
  inputData = ""
  scanPos = 0
  outputBuffer = newStringOfCap(flushBlockBytes)
  canvasColor = newSeq[uint8](maxCanvasSide * maxCanvasSide)
  canvasCount = newSeq[int16](maxCanvasSide * maxCanvasSide)
  softColor = newSeq[int16](maxSoftArea * alphabetSize)
  softTotal = newSeq[int16](maxSoftArea)
  softMax = newSeq[int16](maxSoftArea)
  rngState = baseRngSeed
  exactGrid = newSeq[uint8](128)
  exactCount = newSeq[int16](128)
  exactNodes = 0
  exactLimit = 0

proc nextRand(): uint64 {.inline.} =
  var state = rngState
  state = state xor (state shl 13)
  state = state xor (state shr 7)
  state = state xor (state shl 17)
  rngState = state
  state

proc randBelow(limit: int): int {.inline.} =
  if limit <= 1: 0 else: int(nextRand() mod uint64(limit))

proc readAllInput() =
  var line = ""
  inputData.setLen(0)
  while readLine(stdin, line):
    inputData.add(line)
    inputData.add('\n')

proc nextInt(): int =
  while scanPos < inputData.len and int(inputData[scanPos]) <= asciiSpace: inc scanPos
  var value = 0
  while scanPos < inputData.len and int(inputData[scanPos]) > asciiSpace:
    value = value * 10 + (int(inputData[scanPos]) - 48)
    inc scanPos
  value

proc nextToken(): string =
  while scanPos < inputData.len and int(inputData[scanPos]) <= asciiSpace: inc scanPos
  let startPos = scanPos
  while scanPos < inputData.len and int(inputData[scanPos]) > asciiSpace: inc scanPos
  inputData[startPos ..< scanPos]

proc flushOutput(force: bool) =
  if outputBuffer.len >= flushBlockBytes or (force and outputBuffer.len > 0):
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

proc makeRotated(src: seq[uint8], srcH, srcW, mode: int): Rotation =
  let dstH = if (mode and 1) == 0: srcH else: srcW
  let dstW = if (mode and 1) == 0: srcW else: srcH
  result = Rotation(rows: dstH, cols: dstW, cells: newSeq[uint8](dstH * dstW))
  for row in 0 ..< dstH:
    for col in 0 ..< dstW:
      let srcPos =
        if mode == 0: row * srcW + col
        elif mode == 1: (srcH - 1 - col) * srcW + row
        elif mode == 2: (srcH - 1 - row) * srcW + (srcW - 1 - col)
        else: col * srcW + (srcW - 1 - row)
      result.cells[row * dstW + col] = src[srcPos]

proc sameRotation(leftRot, rightRot: Rotation): bool =
  if leftRot.rows != rightRot.rows or leftRot.cols != rightRot.cols: return false
  for idx in 0 ..< leftRot.cells.len:
    if leftRot.cells[idx] != rightRot.cells[idx]: return false
  true

proc containsRotation(outer, inner: Rotation): bool =
  if inner.rows > outer.rows or inner.cols > outer.cols: return false
  for baseR in 0 .. (outer.rows - inner.rows):
    for baseC in 0 .. (outer.cols - inner.cols):
      var matched = true
      for dr in 0 ..< inner.rows:
        let outOff = (baseR + dr) * outer.cols + baseC
        let inOff = dr * inner.cols
        for dc in 0 ..< inner.cols:
          if outer.cells[outOff + dc] != inner.cells[inOff + dc]:
            matched = false; break
        if not matched: break
      if matched: return true
  false

proc themeSubsumedBy(smallTheme, bigTheme: Theme): bool =
  for outer in bigTheme.rots:
    if containsRotation(outer, smallTheme.rots[0]): return true
  false

proc buildChecks(rot: var Rotation, globalFreq: array[alphabetSize, int], localFreq: array[alphabetSize, int16]) =
  let total = rot.rows * rot.cols
  rot.checks = newSeq[CheckCell](total)
  var prios = newSeq[int](total)
  var pos = 0
  for row in 0 ..< rot.rows:
    for col in 0 ..< rot.cols:
      let color = rot.cells[row * rot.cols + col]
      let dist = abs(2 * row - rot.rows + 1) + abs(2 * col - rot.cols + 1)
      rot.checks[pos] = CheckCell(rowOff: int16(row), colOff: int16(col), color: color)
      prios[pos] = localFreq[color].int * 100000 + globalFreq[color] * 100 - dist
      inc pos
  for idx in 1 ..< total:
    let cell = rot.checks[idx]
    let prio = prios[idx]
    var shift = idx - 1
    while shift >= 0 and prios[shift] > prio:
      rot.checks[shift + 1] = rot.checks[shift]
      prios[shift + 1] = prios[shift]
      dec shift
    rot.checks[shift + 1] = cell
    prios[shift + 1] = prio

proc clearCanvas(minR, maxR, minC, maxC: int) =
  for row in minR .. maxR:
    let base = row * maxCanvasSide
    for col in minC .. maxC:
      canvasColor[base + col] = emptyColor
      canvasCount[base + col] = 0

proc placeCanvas(rot: Rotation, topR, leftC: int) =
  for dr in 0 ..< rot.rows:
    let dst = (topR + dr) * maxCanvasSide + leftC
    let src = dr * rot.cols
    for dc in 0 ..< rot.cols:
      canvasColor[dst + dc] = rot.cells[src + dc]
      canvasCount[dst + dc] = canvasCount[dst + dc] + 1'i16

proc expandBounds(rot: Rotation, topR, leftC: int, minR, maxR, minC, maxC: var int) {.inline.} =
  if topR < minR: minR = topR
  if topR + rot.rows - 1 > maxR: maxR = topR + rot.rows - 1
  if leftC < minC: minC = leftC
  if leftC + rot.cols - 1 > maxC: maxC = leftC + rot.cols - 1

proc overlapOnCanvas(rot: Rotation, topR, leftC: int): int {.inline.} =
  var overlap = 0
  for item in rot.checks:
    let color = canvasColor[(topR + int(item.rowOff)) * maxCanvasSide + (leftC + int(item.colOff))]
    if color != emptyColor:
      if color != item.color: return -1
      inc overlap
  overlap

proc extractCanvas(minR, maxR, minC, maxC: int, places: seq[Placement]): Solution =
  let height = maxR - minR + 1
  let width = maxC - minC + 1
  result = Solution(rows: height, cols: width, area: height * width, grid: newSeq[uint8](height * width), places: newSeq[Placement](places.len), hasPlaces: places.len > 0)
  for dr in 0 ..< height:
    let src = (minR + dr) * maxCanvasSide + minC
    for dc in 0 ..< width:
      let color = canvasColor[src + dc]
      result.grid[dr * width + dc] = if color == emptyColor: 0'u8 else: color
  for idx in 0 ..< places.len:
    result.places[idx] = Placement(rotIdx: places[idx].rotIdx, row: places[idx].row - minR, col: places[idx].col - minC)

proc blitGrid(dst: var seq[uint8], dstW: int, src: seq[uint8], srcH, srcW, offR, offC: int) =
  for dr in 0 ..< srcH:
    let dstOff = (offR + dr) * dstW + offC
    let srcOff = dr * srcW
    for dc in 0 ..< srcW: dst[dstOff + dc] = src[srcOff + dc]

proc sortOrderByKey(order: var seq[int], keysA, keysB: seq[int]) =
  for idx in 1 ..< order.len:
    let hold = order[idx]
    var shift = idx - 1
    while shift >= 0 and (keysA[order[shift]] < keysA[hold] or (keysA[order[shift]] == keysA[hold] and keysB[order[shift]] < keysB[hold])):
      order[shift + 1] = order[shift]
      dec shift
    order[shift + 1] = hold

proc buildStrip(themes: seq[Theme], horizontal: bool): Solution =
  let count = themes.len
  var maxCross = 0
  var totalMain = 0
  var chosen = newSeq[int](count)
  for idx in 0 ..< count:
    var picked = 0
    for rotIdx, cand in themes[idx].rots:
      if (horizontal and cand.rows <= cand.cols) or ((not horizontal) and cand.cols <= cand.rows):
        picked = rotIdx; break
    chosen[idx] = picked
    let rot = themes[idx].rots[picked]
    let cross = if horizontal: rot.rows else: rot.cols
    let main = if horizontal: rot.cols else: rot.rows
    if cross > maxCross: maxCross = cross
    totalMain += main
  let height = if horizontal: maxCross else: totalMain
  let width = if horizontal: totalMain else: maxCross
  result = Solution(rows: height, cols: width, area: height * width, grid: newSeq[uint8](height * width), places: newSeq[Placement](count), hasPlaces: true)
  var cursor = 0
  for idx in 0 ..< count:
    let rot = themes[idx].rots[chosen[idx]]
    let topR = if horizontal: 0 else: cursor
    let leftC = if horizontal: cursor else: 0
    result.places[idx] = Placement(rotIdx: chosen[idx], row: topR, col: leftC)
    blitGrid(result.grid, width, rot.cells, rot.rows, rot.cols, topR, leftC)
    cursor += (if horizontal: rot.cols else: rot.rows)

proc buildShelf(themes: seq[Theme], targetWidth: int): Solution =
  let count = themes.len
  var order = newSeq[int](count)
  var keysA = newSeq[int](count)
  var keysB = newSeq[int](count)
  for idx in 0 ..< count:
    order[idx] = idx; keysA[idx] = themes[idx].maxSide; keysB[idx] = themes[idx].area
  sortOrderByKey(order, keysA, keysB)
  var places = newSeq[Placement](count)
  var curR = 0; var curC = 0; var shelfH = 0; var usedW = 0
  for themeIdx in order:
    var picked = 0; var bestH = 1000000
    for rotIdx, cand in themes[themeIdx].rots:
      if cand.cols <= targetWidth and cand.rows < bestH:
        bestH = cand.rows; picked = rotIdx
    let rot = themes[themeIdx].rots[picked]
    if curC > 0 and curC + rot.cols > targetWidth:
      curR += shelfH; curC = 0; shelfH = 0
    places[themeIdx] = Placement(rotIdx: picked, row: curR, col: curC)
    curC += rot.cols
    if curC > usedW: usedW = curC
    if rot.rows > shelfH: shelfH = rot.rows
  let totalH = curR + shelfH
  result = Solution(rows: totalH, cols: usedW, area: totalH * usedW, grid: newSeq[uint8](totalH * usedW), places: places, hasPlaces: true)
  for idx in 0 ..< count:
    let rot = themes[idx].rots[places[idx].rotIdx]
    blitGrid(result.grid, usedW, rot.cells, rot.rows, rot.cols, places[idx].row, places[idx].col)

proc bestFit(theme: Theme, minR, maxR, minC, maxC, areaCap, tieMode: int, stopFull: bool): tuple[ok: bool, rotIdx, row, col, area, perim, ov: int] =
  let curArea = (maxR - minR + 1) * (maxC - minC + 1)
  let curWidth = maxC - minC + 1
  var bestArea = areaCap + 1
  var bestPerim = 100000000
  var bestOv = -1
  var bestRot = 0; var bestR = 0; var bestC = 0; var found = false
  for rotIdx, rot in theme.rots:
    let total = rot.rows * rot.cols
    for candR in (minR - rot.rows) .. (maxR + 1):
      if candR < 0 or candR + rot.rows > maxCanvasSide: continue
      let nextH = max(maxR, candR + rot.rows - 1) - min(minR, candR) + 1
      if nextH * curWidth > bestArea: continue
      for candC in (minC - rot.cols) .. (maxC + 1):
        if candC < 0 or candC + rot.cols > maxCanvasSide: continue
        let nextW = max(maxC, candC + rot.cols - 1) - min(minC, candC) + 1
        let nextArea = nextH * nextW
        if nextArea > bestArea: continue
        let nextPerim = nextH + nextW
        if nextArea == bestArea:
          if tieMode == 0 and nextPerim > bestPerim: continue
          if tieMode == 1 and total <= bestOv: continue
        let ov = overlapOnCanvas(rot, candR, candC)
        if ov < 0: continue
        var take = not found or nextArea < bestArea
        if not take and nextArea == bestArea:
          take = if tieMode == 0: (nextPerim < bestPerim or (nextPerim == bestPerim and ov > bestOv))
                 else: (ov > bestOv or (ov == bestOv and nextPerim < bestPerim))
        if take:
          found = true; bestArea = nextArea; bestPerim = nextPerim; bestOv = ov
          bestRot = rotIdx; bestR = candR; bestC = candC
          if stopFull and bestArea == curArea and bestOv == total:
            return (true, bestRot, bestR, bestC, bestArea, bestPerim, bestOv)
  (found, bestRot, bestR, bestC, bestArea, bestPerim, bestOv)

proc buildClusterPack(themes: seq[Theme], maxGrowthPct, areaCap: int): Solution =
  let count = themes.len
  var assigned = newSeq[bool](count)
  var cH = newSeq[int](0); var cW = newSeq[int](0)
  var cMembers = newSeq[seq[int]](0); var cLocal = newSeq[seq[Placement]](0)
  var cGrid = newSeq[seq[uint8]](0)
  var maxSingle = 0
  for idx in 0 ..< count:
    if themes[idx].maxSide > maxSingle: maxSingle = themes[idx].maxSide
  var done = 0
  while done < count:
    var seed = -1
    for idx in 0 ..< count:
      if not assigned[idx] and (seed < 0 or themes[idx].area > themes[seed].area): seed = idx
    assigned[seed] = true; inc done
    var members = @[seed]
    let seedRot = themes[seed].rots[0]
    var minR = canvasOrigin; var maxR = canvasOrigin + seedRot.rows - 1
    var minC = canvasOrigin; var maxC = canvasOrigin + seedRot.cols - 1
    var local = @[Placement(rotIdx: 0, row: minR, col: minC)]
    placeCanvas(seedRot, minR, minC)
    while done < count:
      let curArea = (maxR - minR + 1) * (maxC - minC + 1)
      var pick = -1; var pickRot = 0; var pickR = 0; var pickC = 0; var pickGrow = 100000000; var pickOv = -1
      for cand in 0 ..< count:
        if assigned[cand]: continue
        let growCap = (themes[cand].area * maxGrowthPct) div 100
        let fit = bestFit(themes[cand], minR, maxR, minC, maxC, curArea + growCap, 0, true)
        if not fit.ok or fit.ov <= 0: continue
        let grow = fit.area - curArea
        if grow <= growCap and (pick < 0 or grow < pickGrow or (grow == pickGrow and fit.ov > pickOv)):
          pick = cand; pickRot = fit.rotIdx; pickR = fit.row; pickC = fit.col; pickGrow = grow; pickOv = fit.ov
      if pick < 0: break
      let rot = themes[pick].rots[pickRot]
      placeCanvas(rot, pickR, pickC)
      assigned[pick] = true; inc done
      members.add(pick)
      local.add(Placement(rotIdx: pickRot, row: pickR, col: pickC))
      expandBounds(rot, pickR, pickC, minR, maxR, minC, maxC)
    let boxH = maxR - minR + 1
    let boxW = maxC - minC + 1
    var buf = newSeq[uint8](boxH * boxW)
    for dr in 0 ..< boxH:
      let src = (minR + dr) * maxCanvasSide + minC
      for dc in 0 ..< boxW:
        let color = canvasColor[src + dc]
        if color != emptyColor: buf[dr * boxW + dc] = color
    for idx in 0 ..< local.len:
      local[idx].row -= minR; local[idx].col -= minC
    clearCanvas(minR, maxR, minC, maxC)
    cH.add(boxH); cW.add(boxW); cMembers.add(members); cLocal.add(local); cGrid.add(buf)
  let cCount = cH.len
  var cOrder = newSeq[int](cCount)
  for idx in 0 ..< cCount: cOrder[idx] = idx
  sortOrderByKey(cOrder, cH, cW)
  var sumW = 0; var maxW = 0; var maxH = 0
  for idx in 0 ..< cCount:
    sumW += cW[idx]
    if cW[idx] > maxW: maxW = cW[idx]
    if cH[idx] > maxH: maxH = cH[idx]
  result = Solution(area: areaCap + 1)
  var targetW = maxW
  while targetW <= sumW + maxSingle:
    var curR = 0; var curC = 0; var shelfH = 0; var usedW = 0
    var posR = newSeq[int](cCount); var posC = newSeq[int](cCount)
    for cIdx in cOrder:
      if curC > 0 and curC + cW[cIdx] > targetW:
        curR += shelfH; curC = 0; shelfH = 0
      posR[cIdx] = curR; posC[cIdx] = curC
      curC += cW[cIdx]
      if curC > usedW: usedW = curC
      if cH[cIdx] > shelfH: shelfH = cH[cIdx]
    let totalH = curR + shelfH
    if totalH * usedW < result.area:
      var grid = newSeq[uint8](totalH * usedW)
      var places = newSeq[Placement](count)
      for idx in 0 ..< cCount:
        blitGrid(grid, usedW, cGrid[idx], cH[idx], cW[idx], posR[idx], posC[idx])
        for mIdx in 0 ..< cMembers[idx].len:
          let lp = cLocal[idx][mIdx]
          places[cMembers[idx][mIdx]] = Placement(rotIdx: lp.rotIdx, row: posR[idx] + lp.row, col: posC[idx] + lp.col)
      result = Solution(rows: totalH, cols: usedW, area: totalH * usedW, grid: grid, places: places, hasPlaces: true)
    if targetW >= sumW: break
    targetW += max(1, maxSingle div 2)

proc fillBestNext(themes: seq[Theme], placed: var seq[bool], places: var seq[Placement], minR, maxR, minC, maxC: var int, startStep, areaCap, mode: int): bool =
  let count = themes.len
  for step in startStep ..< count:
    let curArea = (maxR - minR + 1) * (maxC - minC + 1)
    var pick = -1; var pickRot = 0; var pickR = 0; var pickC = 0
    var bestA = 1000000000; var bestB = -1000000000; var bestC = 1000000000
    for idx in 0 ..< count:
      if placed[idx]: continue
      let fit = bestFit(themes[idx], minR, maxR, minC, maxC, areaCap, 0, mode == 0)
      if not fit.ok: continue
      var sA = fit.area; var sB = fit.ov; var sC = fit.perim
      if mode == 1:
        sA = fit.area - curArea; sB = (fit.ov * 1000) div themes[idx].area
      elif mode == 2:
        sA = if fit.area == curArea: -1000000 - (fit.ov * 1000) div themes[idx].area else: fit.area - curArea
        sC = -themes[idx].area
      if pick < 0 or sA < bestA or (sA == bestA and (sB > bestB or (sB == bestB and sC < bestC))):
        pick = idx; pickRot = fit.rotIdx; pickR = fit.row; pickC = fit.col; bestA = sA; bestB = sB; bestC = sC
    if pick < 0: return false
    let rot = themes[pick].rots[pickRot]
    placeCanvas(rot, pickR, pickC)
    placed[pick] = true
    places[pick] = Placement(rotIdx: pickRot, row: pickR, col: pickC)
    expandBounds(rot, pickR, pickC, minR, maxR, minC, maxC)
  true

proc runGreedyOrder(themes: seq[Theme], order: seq[int], areaCap, tieMode: int): Solution =
  var places = newSeq[Placement](themes.len)
  let first = order[0]
  let firstRot = themes[first].rots[0]
  var minR = canvasOrigin; var maxR = canvasOrigin + firstRot.rows - 1
  var minC = canvasOrigin; var maxC = canvasOrigin + firstRot.cols - 1
  placeCanvas(firstRot, minR, minC)
  places[first] = Placement(rotIdx: 0, row: minR, col: minC)
  var ok = true
  for step in 1 ..< themes.len:
    let idx = order[step]
    let fit = bestFit(themes[idx], minR, maxR, minC, maxC, areaCap, tieMode, true)
    if not fit.ok: ok = false; break
    let rot = themes[idx].rots[fit.rotIdx]
    placeCanvas(rot, fit.row, fit.col)
    places[idx] = Placement(rotIdx: fit.rotIdx, row: fit.row, col: fit.col)
    expandBounds(rot, fit.row, fit.col, minR, maxR, minC, maxC)
  result = if ok: extractCanvas(minR, maxR, minC, maxC, places) else: Solution(area: areaCap + 1)
  clearCanvas(minR, maxR, minC, maxC)

proc runSeedGreedy(themes: seq[Theme], first, second, secondRot, dr, dc, areaCap, mode: int): Solution =
  var placed = newSeq[bool](themes.len)
  var places = newSeq[Placement](themes.len)
  let rotA = themes[first].rots[0]
  var minR = canvasOrigin; var maxR = canvasOrigin + rotA.rows - 1
  var minC = canvasOrigin; var maxC = canvasOrigin + rotA.cols - 1
  placeCanvas(rotA, canvasOrigin, canvasOrigin)
  placed[first] = true
  places[first] = Placement(rotIdx: 0, row: canvasOrigin, col: canvasOrigin)
  var startStep = 1
  if second >= 0:
    let rotB = themes[second].rots[secondRot]
    placeCanvas(rotB, canvasOrigin + dr, canvasOrigin + dc)
    expandBounds(rotB, canvasOrigin + dr, canvasOrigin + dc, minR, maxR, minC, maxC)
    placed[second] = true
    places[second] = Placement(rotIdx: secondRot, row: canvasOrigin + dr, col: canvasOrigin + dc)
    startStep = 2
  let ok = ((maxR - minR + 1) * (maxC - minC + 1) <= areaCap) and fillBestNext(themes, placed, places, minR, maxR, minC, maxC, startStep, areaCap, mode)
  result = if ok: extractCanvas(minR, maxR, minC, maxC, places) else: Solution(area: areaCap + 1)
  clearCanvas(minR, maxR, minC, maxC)

proc polishLns(themes: seq[Theme], bestSol: var Solution, iterations: int) =
  let count = themes.len
  if count <= 2 or not bestSol.hasPlaces: return
  var trial = newSeq[Placement](count)
  var removed = newSeq[bool](count)
  var borders = newSeq[int](count)
  var order = newSeq[int](count)
  for iter in 0 ..< iterations:
    let baseH = bestSol.rows; let baseW = bestSol.cols
    let shiftR = max(30, canvasOrigin - baseH div 2)
    let shiftC = max(30, canvasOrigin - baseW div 2)
    if shiftR + baseH >= maxCanvasSide - 30 or shiftC + baseW >= maxCanvasSide - 30: return
    var bCount = 0
    for idx in 0 ..< count:
      let pl = bestSol.places[idx]
      let rot = themes[idx].rots[pl.rotIdx]
      trial[idx] = Placement(rotIdx: pl.rotIdx, row: pl.row + shiftR, col: pl.col + shiftC)
      removed[idx] = false
      if pl.row == 0 or pl.col == 0 or pl.row + rot.rows == baseH or pl.col + rot.cols == baseW:
        borders[bCount] = idx; inc bCount
    let remCount = if iter mod 4 == 0: 1 elif iter mod 4 == 3: min(3, count - 1) else: min(2, count - 1)
    var picked = 0
    while picked < remCount:
      let cand = if bCount > 0 and randBelow(4) < 3: borders[randBelow(bCount)] else: randBelow(count)
      if not removed[cand]:
        removed[cand] = true; order[picked] = cand; inc picked
    var minR = maxCanvasSide; var maxR = -1; var minC = maxCanvasSide; var maxC = -1
    for idx in 0 ..< count:
      if not removed[idx]:
        let pl = trial[idx]; let rot = themes[idx].rots[pl.rotIdx]
        placeCanvas(rot, pl.row, pl.col)
        expandBounds(rot, pl.row, pl.col, minR, maxR, minC, maxC)
    if maxR < minR: continue
    for idx in countdown(remCount - 1, 1): swap(order[idx], order[randBelow(idx + 1)])
    var ok = true
    for ordIdx in 0 ..< remCount:
      let idx = order[ordIdx]
      let fit = bestFit(themes[idx], minR, maxR, minC, maxC, bestSol.area, ordIdx mod 2, true)
      if not fit.ok: ok = false; break
      let rot = themes[idx].rots[fit.rotIdx]
      placeCanvas(rot, fit.row, fit.col)
      trial[idx] = Placement(rotIdx: fit.rotIdx, row: fit.row, col: fit.col)
      expandBounds(rot, fit.row, fit.col, minR, maxR, minC, maxC)
    if ok:
      let area = (maxR - minR + 1) * (maxC - minC + 1)
      let perim = (maxR - minR + 1) + (maxC - minC + 1)
      let oldPerim = bestSol.rows + bestSol.cols
      if area < bestSol.area or (area == bestSol.area and (perim < oldPerim or (perim == oldPerim and randBelow(3) == 0))):
        bestSol = extractCanvas(minR, maxR, minC, maxC, trial)
    clearCanvas(minR, maxR, minC, maxC)

proc softPlace(rot: Rotation, topR, leftC, width: int, conflicts: var int) =
  for dr in 0 ..< rot.rows:
    let base = (topR + dr) * width + leftC
    let src = dr * rot.cols
    for dc in 0 ..< rot.cols:
      let cell = base + dc
      let pos = cell * alphabetSize + int(rot.cells[src + dc])
      let cnt = softColor[pos] + 1'i16
      softColor[pos] = cnt
      softTotal[cell] = softTotal[cell] + 1'i16
      if cnt > softMax[cell]: softMax[cell] = cnt
      else: inc conflicts

proc softUnplace(rot: Rotation, topR, leftC, width: int, conflicts: var int) =
  for dr in 0 ..< rot.rows:
    let base = (topR + dr) * width + leftC
    let src = dr * rot.cols
    for dc in 0 ..< rot.cols:
      let cell = base + dc
      let pos = cell * alphabetSize + int(rot.cells[src + dc])
      let oldCnt = softColor[pos]
      softColor[pos] = oldCnt - 1'i16
      softTotal[cell] = softTotal[cell] - 1'i16
      let oldMax = softMax[cell]
      if oldCnt == oldMax:
        var nextMax = 0'i16
        let freqBase = cell * alphabetSize
        for ch in 0 ..< alphabetSize:
          if softColor[freqBase + ch] > nextMax: nextMax = softColor[freqBase + ch]
        softMax[cell] = nextMax
        if nextMax == oldMax: dec conflicts
      else:
        dec conflicts

proc softDelta(rot: Rotation, topR, leftC, width, cap: int): int {.inline.} =
  var delta = 0
  for item in rot.checks:
    let cell = (topR + int(item.rowOff)) * width + (leftC + int(item.colOff))
    if softColor[cell * alphabetSize + int(item.color)] < softMax[cell]:
      inc delta
      if delta > cap: return delta
  delta

proc hasConflict(rot: Rotation, topR, leftC, width: int): bool {.inline.} =
  for dr in 0 ..< rot.rows:
    let base = (topR + dr) * width + leftC
    for dc in 0 ..< rot.cols:
      if softTotal[base + dc] > softMax[base + dc]: return true
  false

proc clearSoft(area: int) =
  for cell in 0 ..< area:
    if softTotal[cell] != 0:
      softTotal[cell] = 0; softMax[cell] = 0
      let base = cell * alphabetSize
      for ch in 0 ..< alphabetSize: softColor[base + ch] = 0

proc extractSoft(height, width: int, places: seq[Placement]): Solution =
  let area = height * width
  result = Solution(rows: height, cols: width, area: area, grid: newSeq[uint8](area), places: places, hasPlaces: true)
  for cell in 0 ..< area:
    if softTotal[cell] > 0:
      let base = cell * alphabetSize
      for ch in 0 ..< alphabetSize:
        if softColor[base + ch] > 0: result.grid[cell] = uint8(ch); break
  clearSoft(area)

proc packFixedRect(themes: seq[Theme], targetH, targetW: int, seed: Solution, steps: int): tuple[ok: bool, sol: Solution] =
  let count = themes.len
  let area = targetH * targetW
  if area > maxSoftArea or targetH <= 0 or targetW <= 0: return (false, Solution())
  var validRots = newSeq[seq[int]](count)
  for idx in 0 ..< count:
    validRots[idx] = @[]
    for rotIdx, rot in themes[idx].rots:
      if rot.rows <= targetH and rot.cols <= targetW: validRots[idx].add(rotIdx)
    if validRots[idx].len == 0: return (false, Solution())
  clearSoft(area)
  var places = newSeq[Placement](count)
  var conflicts = 0
  let transpose = seed.hasPlaces and seed.cols <= targetH + 4 and seed.rows <= targetW + 4 and (seed.rows > targetH + 1 or seed.cols > targetW + 1)
  for idx in 0 ..< count:
    var chosenRot = validRots[idx][randBelow(validRots[idx].len)]
    var chosenR = 0; var chosenC = 0
    if seed.hasPlaces:
      let sp = seed.places[idx]
      let sr = themes[idx].rots[sp.rotIdx]
      var wantRot = sp.rotIdx
      if transpose:
        for rotIdx in validRots[idx]:
          let cand = themes[idx].rots[rotIdx]
          if cand.rows == sr.cols and cand.cols == sr.rows: wantRot = rotIdx; break
      let chk = themes[idx].rots[wantRot]
      if chk.rows <= targetH and chk.cols <= targetW:
        chosenRot = wantRot
        chosenR = max(0, min(targetH - chk.rows, if transpose: sp.col else: sp.row))
        chosenC = max(0, min(targetW - chk.cols, if transpose: sp.row else: sp.col))
      else:
        chosenR = randBelow(targetH - themes[idx].rots[chosenRot].rows + 1)
        chosenC = randBelow(targetW - themes[idx].rots[chosenRot].cols + 1)
    else:
      chosenR = randBelow(targetH - themes[idx].rots[chosenRot].rows + 1)
      chosenC = randBelow(targetW - themes[idx].rots[chosenRot].cols + 1)
    places[idx] = Placement(rotIdx: chosenRot, row: chosenR, col: chosenC)
    softPlace(themes[idx].rots[chosenRot], chosenR, chosenC, targetW, conflicts)
  if conflicts == 0: return (true, extractSoft(targetH, targetW, places))
  var bad = newSeq[int](count)
  var tabu = newSeq[int](count)
  let exhaustive = area <= 450
  var lastBest = conflicts
  var stale = 0
  for step in 1 .. steps:
    var badCount = 0
    for idx in 0 ..< count:
      let pl = places[idx]
      if hasConflict(themes[idx].rots[pl.rotIdx], pl.row, pl.col, targetW):
        bad[badCount] = idx; inc badCount
    if badCount == 0: break
    var pick = if randBelow(10) == 0: randBelow(count) else: bad[randBelow(badCount)]
    if badCount > 1 and tabu[pick] > step: pick = bad[randBelow(badCount)]
    let oldPl = places[pick]
    softUnplace(themes[pick].rots[oldPl.rotIdx], oldPl.row, oldPl.col, targetW, conflicts)
    var bestRot = oldPl.rotIdx; var bestR = oldPl.row; var bestC = oldPl.col
    var bestDelta = 100000000; var ties = 0
    let rots = validRots[pick]
    if exhaustive:
      for rotIdx in rots:
        let rot = themes[pick].rots[rotIdx]
        for candR in 0 .. (targetH - rot.rows):
          for candC in 0 .. (targetW - rot.cols):
            if rotIdx == oldPl.rotIdx and candR == oldPl.row and candC == oldPl.col and stale > 30: continue
            let delta = softDelta(rot, candR, candC, targetW, bestDelta)
            if delta < bestDelta or (delta == bestDelta and (ties = ties + 1; randBelow(ties) == 0)):
              if delta < bestDelta: ties = 1
              bestDelta = delta; bestRot = rotIdx; bestR = candR; bestC = candC
    else:
      for tryIdx in 0 ..< 120:
        let rotIdx = rots[randBelow(rots.len)]
        let rot = themes[pick].rots[rotIdx]
        let maxR = targetH - rot.rows; let maxC = targetW - rot.cols
        let candR = if tryIdx < 48: max(0, min(maxR, oldPl.row + randBelow(9) - 4)) else: randBelow(maxR + 1)
        let candC = if tryIdx < 48: max(0, min(maxC, oldPl.col + randBelow(9) - 4)) else: randBelow(maxC + 1)
        let delta = softDelta(rot, candR, candC, targetW, bestDelta)
        if delta < bestDelta or (delta == bestDelta and (ties = ties + 1; randBelow(ties) == 0)):
          if delta < bestDelta: ties = 1
          bestDelta = delta; bestRot = rotIdx; bestR = candR; bestC = candC
    if stale > 80 and randBelow(12) == 0:
      bestRot = rots[randBelow(rots.len)]
      let rot = themes[pick].rots[bestRot]
      bestR = randBelow(targetH - rot.rows + 1)
      bestC = randBelow(targetW - rot.cols + 1)
    softPlace(themes[pick].rots[bestRot], bestR, bestC, targetW, conflicts)
    places[pick] = Placement(rotIdx: bestRot, row: bestR, col: bestC)
    tabu[pick] = step + 2
    if conflicts == 0: return (true, extractSoft(targetH, targetW, places))
    if conflicts < lastBest: lastBest = conflicts; stale = 0
    else: inc stale
    if area > 800 and stale > 120 and conflicts > 24: break
    if stale > 320:
      stale = 0
      for idx in 0 ..< min(3, count):
        let chosen = randBelow(count)
        let prev = places[chosen]
        softUnplace(themes[chosen].rots[prev.rotIdx], prev.row, prev.col, targetW, conflicts)
        let newRot = validRots[chosen][randBelow(validRots[chosen].len)]
        let rot = themes[chosen].rots[newRot]
        let newR = randBelow(targetH - rot.rows + 1)
        let newC = randBelow(targetW - rot.cols + 1)
        softPlace(rot, newR, newC, targetW, conflicts)
        places[chosen] = Placement(rotIdx: newRot, row: newR, col: newC)
      lastBest = conflicts
  clearSoft(area)
  (false, Solution())

proc exactDfs(themes: seq[Theme], depth, targetH, targetW: int, places: var seq[Placement]): bool =
  if depth == themes.len: return true
  inc exactNodes
  if exactNodes > exactLimit: return false
  for rotIdx, rot in themes[depth].rots:
    if rot.rows > targetH or rot.cols > targetW: continue
    let maxR = if depth == 0: (targetH - rot.rows) div 2 else: targetH - rot.rows
    for topR in 0 .. maxR:
      for leftC in 0 .. (targetW - rot.cols):
        var ok = true
        for item in rot.checks:
          let color = exactGrid[(topR + int(item.rowOff)) * targetW + (leftC + int(item.colOff))]
          if color != emptyColor and color != item.color: ok = false; break
        if not ok: continue
        for dr in 0 ..< rot.rows:
          let base = (topR + dr) * targetW + leftC
          let src = dr * rot.cols
          for dc in 0 ..< rot.cols:
            exactGrid[base + dc] = rot.cells[src + dc]
            inc exactCount[base + dc]
        places[depth] = Placement(rotIdx: rotIdx, row: topR, col: leftC)
        if exactDfs(themes, depth + 1, targetH, targetW, places): return true
        for dr in 0 ..< rot.rows:
          let base = (topR + dr) * targetW + leftC
          for dc in 0 ..< rot.cols:
            dec exactCount[base + dc]
            if exactCount[base + dc] == 0: exactGrid[base + dc] = emptyColor
  false

proc tryExactSmall(themes: seq[Theme], targetH, targetW, budget: int): tuple[ok: bool, sol: Solution] =
  let area = targetH * targetW
  if area > 128: return (false, Solution())
  for idx in 0 ..< area: exactGrid[idx] = emptyColor; exactCount[idx] = 0
  var places = newSeq[Placement](themes.len)
  exactNodes = 0; exactLimit = budget
  if exactDfs(themes, 0, targetH, targetW, places):
    var sol = Solution(rows: targetH, cols: targetW, area: area, grid: newSeq[uint8](area), places: places, hasPlaces: true)
    for idx in 0 ..< area:
      if exactGrid[idx] != emptyColor: sol.grid[idx] = exactGrid[idx]
    return (true, sol)
  (false, Solution())

proc solveCase(caseIdx: int) =
  let rawCount = nextInt()
  var raw = newSeq[Theme](rawCount)
  var maxDim = 0
  for idx in 0 ..< rawCount:
    let rows = nextInt(); let cols = nextInt()
    maxDim = max(maxDim, max(rows, cols))
    var cells = newSeq[uint8](rows * cols)
    for row in 0 ..< rows:
      let text = nextToken()
      for col in 0 ..< cols: cells[row * cols + col] = uint8(int(text[col]) - asciiLowerA)
    var theme = Theme(area: rows * cols, maxSide: max(rows, cols), minSide: min(rows, cols), rots: @[])
    for mode in 0 .. 3:
      let cand = makeRotated(cells, rows, cols, mode)
      var dup = false
      for prev in theme.rots:
        if sameRotation(prev, cand): dup = true; break
      if not dup: theme.rots.add(cand)
    for color in cells: inc theme.freq[int(color)]
    raw[idx] = theme
  let maxAllowed = maxDim * maxDim * rawCount
  var active = newSeq[bool](rawCount)
  for idx in 0 ..< rawCount: active[idx] = true
  for i in 0 ..< rawCount:
    if not active[i]: continue
    for j in 0 ..< rawCount:
      if i == j or not active[j] or raw[i].area > raw[j].area or (raw[i].area == raw[j].area and j > i): continue
      if themeSubsumedBy(raw[i], raw[j]): active[i] = false; break
  var themes = newSeq[Theme](0)
  var globalFreq: array[alphabetSize, int]
  var maxColorFreq: array[alphabetSize, int]
  var minShort = 0; var minLong = 0; var maxSingle = 0
  for idx in 0 ..< rawCount:
    if active[idx]:
      themes.add(raw[idx])
      minShort = max(minShort, raw[idx].minSide)
      minLong = max(minLong, raw[idx].maxSide)
      maxSingle = max(maxSingle, raw[idx].area)
      for ch in 0 ..< alphabetSize:
        let cnt = int(raw[idx].freq[ch])
        globalFreq[ch] += cnt
        if cnt > maxColorFreq[ch]: maxColorFreq[ch] = cnt
  var colorBound = 0
  for ch in 0 ..< alphabetSize: colorBound += maxColorFreq[ch]
  let lowerBound = max(maxSingle, max(minShort * minLong, colorBound))
  for idx in 0 ..< themes.len:
    for rotIdx in 0 ..< themes[idx].rots.len:
      buildChecks(themes[idx].rots[rotIdx], globalFreq, themes[idx].freq)
  for idx in 1 ..< themes.len:
    let hold = themes[idx]
    var shift = idx - 1
    while shift >= 0 and (themes[shift].area < hold.area or (themes[shift].area == hold.area and themes[shift].maxSide < hold.maxSide)):
      themes[shift + 1] = themes[shift]; dec shift
    themes[shift + 1] = hold
  rngState = baseRngSeed xor (uint64(caseIdx + 1) * 0xBF58476D1CE4E5B9'u64) xor (uint64(themes.len) * 0x94D049BB133111EB'u64)
  let count = themes.len
  var best: Solution
  if count == 1:
    let only = themes[0].rots[0]
    best = Solution(rows: only.rows, cols: only.cols, area: only.rows * only.cols, grid: only.cells)
  elif count == 2:
    best = runSeedGreedy(themes, 0, -1, 0, 0, 0, maxAllowed, 0)
  else:
    best = buildStrip(themes, true)
    let vert = buildStrip(themes, false)
    if vert.area < best.area: best = vert
    var targetW = minLong
    while targetW <= maxDim * 6:
      let shelf = buildShelf(themes, targetW)
      if shelf.area <= maxAllowed and shelf.area < best.area: best = shelf
      targetW += max(1, maxDim div 2)
    var order = newSeq[int](count)
    var areaKeys = newSeq[int](count); var maxKeys = newSeq[int](count); var rareKeys = newSeq[int](count)
    for idx in 0 ..< count:
      order[idx] = idx; areaKeys[idx] = themes[idx].area; maxKeys[idx] = themes[idx].maxSide
      var score = 0
      for ch in 0 ..< alphabetSize:
        if themes[idx].freq[ch] > 0: score += int(themes[idx].freq[ch]) * (10000 - min(9999, globalFreq[ch]))
      rareKeys[idx] = score
    for tieMode in 0 .. 1:
      let cand = runGreedyOrder(themes, order, best.area, tieMode)
      if cand.area < best.area: best = cand
    if best.area > lowerBound:
      for mode in 0 .. 2:
        let bn = runSeedGreedy(themes, 0, -1, 0, 0, 0, best.area, mode)
        if bn.area < best.area: best = bn
      for first in 1 ..< (if count <= 8: count else: 4):
        if best.area == lowerBound: break
        let bn = runSeedGreedy(themes, first, -1, 0, 0, 0, best.area, 0)
        if bn.area < best.area: best = bn
    if best.area > lowerBound:
      sortOrderByKey(order, maxKeys, areaKeys)
      let ms = runGreedyOrder(themes, order, best.area, 0)
      if ms.area < best.area: best = ms
      sortOrderByKey(order, rareKeys, areaKeys)
      let rare = runGreedyOrder(themes, order, best.area, 1)
      if rare.area < best.area: best = rare
    if best.area > lowerBound:
      var bestOv = 0; var pA = 0; var pB = 1; var pRot = 0; var pDr = 0; var pDc = 0
      let pairLimit = if count <= 10: count else: 8
      for idxA in 0 ..< pairLimit:
        let rotA = themes[idxA].rots[0]
        clearCanvas(canvasOrigin, canvasOrigin + rotA.rows - 1, canvasOrigin, canvasOrigin + rotA.cols - 1)
        placeCanvas(rotA, canvasOrigin, canvasOrigin)
        for idxB in (idxA + 1) ..< pairLimit:
          let fit = bestFit(themes[idxB], canvasOrigin, canvasOrigin + rotA.rows - 1, canvasOrigin, canvasOrigin + rotA.cols - 1, (rotA.rows + themes[idxB].maxSide) * (rotA.cols + themes[idxB].maxSide) + 1, 1, false)
          if fit.ok and fit.ov > bestOv:
            bestOv = fit.ov; pA = idxA; pB = idxB; pRot = fit.rotIdx; pDr = fit.row - canvasOrigin; pDc = fit.col - canvasOrigin
        clearCanvas(canvasOrigin, canvasOrigin + rotA.rows - 1, canvasOrigin, canvasOrigin + rotA.cols - 1)
      if bestOv > 0:
        let ps = runSeedGreedy(themes, pA, pB, pRot, pDr, pDc, best.area, 0)
        if ps.area < best.area: best = ps
    if best.area > lowerBound and count >= 4:
      for growthPct in [25, 55]:
        let cl = buildClusterPack(themes, growthPct, best.area)
        if cl.area < best.area: best = cl
    if best.area > lowerBound:
      let randTries = if best.area <= 400: 14 elif best.area <= 1600: 8 else: 5
      for tryIdx in 0 ..< randTries:
        if best.area == lowerBound: break
        for idx in countdown(count - 1, 1): swap(order[idx], order[randBelow(idx + 1)])
        let cand = runGreedyOrder(themes, order, best.area, tryIdx mod 2)
        if cand.area < best.area: best = cand
    if best.area > lowerBound and best.area <= 3600:
      polishLns(themes, best, if best.area <= 400: 55 elif best.area <= 1200: 32 else: 18)
    if best.area > lowerBound and best.area <= maxSoftArea:
      var improved = true; var rounds = 0
      while improved and rounds < 8 and best.area > lowerBound:
        improved = false; inc rounds
        let curS = min(best.rows, best.cols); let curL = max(best.rows, best.cols)
        var targets = newSeq[tuple[area, h, w: int]](0)
        if curS - 1 >= minShort and (curS - 1) * curL >= lowerBound: targets.add(((curS - 1) * curL, curS - 1, curL))
        if curL - 1 >= minLong:
          let ch = min(curS, curL - 1); let cw = max(curS, curL - 1)
          if ch * cw >= lowerBound and ch * cw < best.area: targets.add((ch * cw, ch, cw))
        for ch in max(minShort, curS - 3) .. min(curS + 3, maxDim * 4):
          let cw = (best.area - 1) div ch
          if cw >= max(max(ch, minLong), cw - 1) and cw * ch >= lowerBound and cw * ch < best.area:
            var dup = false
            for prev in targets:
              if prev.h == ch and prev.w == cw: dup = true; break
            if not dup: targets.add((ch * cw, ch, cw))
        for idx in 1 ..< targets.len:
          let hold = targets[idx]; var shift = idx - 1
          while shift >= 0 and targets[shift].area < hold.area: targets[shift + 1] = targets[shift]; dec shift
          targets[shift + 1] = hold
        let budget = if best.area <= 400: 2600 elif best.area <= 1600: 1400 else: 650
        for idx in 0 ..< min(targets.len, 6):
          let packed = packFixedRect(themes, targets[idx].h, targets[idx].w, best, budget)
          if packed.ok: best = packed.sol; improved = true; break
    if best.area > lowerBound and count <= 6 and lowerBound <= 48:
      var candArea = lowerBound; var found = false
      while candArea <= min(best.area - 1, 64) and not found:
        var candH = minShort
        while candH * candH <= candArea:
          if candArea mod candH == 0 and candArea div candH >= minLong:
            let res = tryExactSmall(themes, candH, candArea div candH, 180000)
            if res.ok: best = res.sol; found = true; break
          inc candH
        inc candArea
  if best.area > maxAllowed or best.area <= 0: best = buildStrip(themes, true)
  outputBuffer.add($best.rows); outputBuffer.add(' '); outputBuffer.add($best.cols); outputBuffer.add('\n')
  for row in 0 ..< best.rows:
    let base = row * best.cols
    for col in 0 ..< best.cols: outputBuffer.add(char(asciiLowerA + int(best.grid[base + col])))
    outputBuffer.add('\n')
  flushOutput(false)

proc main() =
  readAllInput()
  for idx in 0 ..< canvasColor.len: canvasColor[idx] = emptyColor
  let testCases = nextInt()
  for caseIdx in 0 ..< testCases: solveCase(caseIdx)
  flushOutput(true)

main()
