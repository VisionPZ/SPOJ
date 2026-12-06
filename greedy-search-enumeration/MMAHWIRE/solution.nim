{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17
const slotBits = 5
const slotMask = 31'u64
const openLimit = 9
const closeBase = 16
const unmatchedTwo = 11
const unmatchedThree = 12
const unreachableCost = 1000000000
const hashTableBits = 15
const hashTableSize = 1 shl hashTableBits
const statePayloadMask = (1'u64 shl 50) - 1'u64
const stateCostShift = 50

type StateTable = object
  keys: seq[uint64]
  slots: seq[int]

proc mixState(value: uint64): uint64 {.inline.} =
  return (value + 0x9e3779b97f4a7c15'u64) * 0xbf58476d1ce4e5b9'u64

proc initStateTable(): StateTable =
  result.keys = newSeq[uint64](hashTableSize)
  result.slots = newSeq[int](0)

proc clearTable(table: var StateTable) =
  for slot in table.slots:
    table.keys[slot] = 0'u64
  table.slots.setLen(0)

proc relax(table: var StateTable, state: uint64, cost: int) {.inline.} =
  let key = state + 1'u64
  var slot = int(mixState(state) shr uint64(64 - hashTableBits))
  while true:
    let entry = table.keys[slot]
    if entry == 0'u64:
      table.keys[slot] = key or (uint64(cost) shl stateCostShift)
      table.slots.add slot
      break
    if (entry and statePayloadMask) == key:
      if cost < int(entry shr stateCostShift):
        table.keys[slot] = key or (uint64(cost) shl stateCostShift)
      break
    slot = (slot + 1) and (hashTableSize - 1)

proc getSlot(state: uint64, index: int): int {.inline.} =
  return int((state shr uint64(index * slotBits)) and slotMask)

proc setSlot(state: uint64, index: int, code: int): uint64 {.inline.} =
  let shift = uint64(index * slotBits)
  return (state and not (slotMask shl shift)) or (uint64(code) shl shift)

proc isPairCode(code: int): bool {.inline.} =
  return (code >= 1 and code <= openLimit) or
         (code >= closeBase + 1 and code <= closeBase + openLimit)

proc pairPartner(position, code: int): int {.inline.} =
  if code >= 1 and code <= openLimit:
    return position + code
  return position - (code - closeBase)

proc linkPair(state: uint64, first, second: int): uint64 {.inline.} =
  var low = first
  var high = second
  if low > high:
    low = second
    high = first
  var result = setSlot(state, low, high - low)
  result = setSlot(result, high, closeBase + (high - low))
  return result

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return value

var stateTableA = initStateTable()
var stateTableB = initStateTable()

proc shortestPath(height, width: int, kinds: seq[int], blocked: seq[bool],
                  startCell, targetCell: int, pathCells: var seq[int]): int =
  if blocked[startCell] or blocked[targetCell]:
    return -1
  var distance = newSeq[int](height * width)
  for index in 0 .. distance.high:
    distance[index] = -1
  var parent = newSeq[int](height * width)
  for index in 0 .. parent.high:
    parent[index] = -1
  var queue = newSeq[int](height * width)
  var head = 0
  var tail = 0
  queue[tail] = startCell
  tail += 1
  distance[startCell] = 0
  while head < tail:
    let cell = queue[head]
    head += 1
    if cell == targetCell:
      break
    let row = cell div width
    let column = cell mod width
    for step in 0 .. 3:
      var nextRow = row
      var nextColumn = column
      if step == 0:
        nextRow -= 1
      elif step == 1:
        nextRow += 1
      elif step == 2:
        nextColumn -= 1
      else:
        nextColumn += 1
      if nextRow < 0 or nextRow >= height or nextColumn < 0 or nextColumn >= width:
        continue
      let nextCell = nextRow * width + nextColumn
      if blocked[nextCell] or kinds[nextCell] == 1:
        continue
      if distance[nextCell] >= 0:
        continue
      distance[nextCell] = distance[cell] + 1
      parent[nextCell] = cell
      queue[tail] = nextCell
      tail += 1
  if distance[targetCell] < 0:
    return -1
  pathCells.setLen(0)
  var current = targetCell
  while current != -1:
    pathCells.add current
    current = parent[current]
  return distance[targetCell]

proc greedyBound(height, width: int, kinds, twoCells, threeCells: seq[int]): int =
  var best = unreachableCost
  for order in 0 .. 1:
    var blocked = newSeq[bool](height * width)
    for index in 0 .. blocked.high:
      blocked[index] = kinds[index] == 1
    var firstStart = twoCells[0]
    var firstTarget = twoCells[1]
    var secondStart = threeCells[0]
    var secondTarget = threeCells[1]
    var firstForbidden = threeCells
    var secondForbidden = twoCells
    if order == 1:
      firstStart = threeCells[0]
      firstTarget = threeCells[1]
      secondStart = twoCells[0]
      secondTarget = twoCells[1]
      firstForbidden = twoCells
      secondForbidden = threeCells
    for forbidden in firstForbidden:
      blocked[forbidden] = true
    var pathCells = newSeq[int](0)
    let firstLength = shortestPath(height, width, kinds, blocked, firstStart, firstTarget, pathCells)
    if firstLength < 0:
      continue
    let firstPath = pathCells
    for index in 0 .. blocked.high:
      blocked[index] = kinds[index] == 1
    for cell in firstPath:
      blocked[cell] = true
    for forbidden in secondForbidden:
      blocked[forbidden] = true
    let secondLength = shortestPath(height, width, kinds, blocked, secondStart, secondTarget, pathCells)
    if secondLength < 0:
      continue
    let total = firstLength + secondLength
    if total < best:
      best = total
  return best


proc boundaryAlternates(height, width: int, kinds: seq[int]): bool =
  var order: array[4, int]
  var count = 0
  for column in 0 .. width - 1:
    let cellKind = kinds[column]
    if cellKind == 2 or cellKind == 3:
      if count < 4: order[count] = cellKind
      count += 1
  for row in 1 .. height - 1:
    let cellKind = kinds[row * width + width - 1]
    if cellKind == 2 or cellKind == 3:
      if count < 4: order[count] = cellKind
      count += 1
  for column in countdown(width - 2, 0):
    let cellKind = kinds[(height - 1) * width + column]
    if cellKind == 2 or cellKind == 3:
      if count < 4: order[count] = cellKind
      count += 1
  for row in countdown(height - 2, 1):
    let cellKind = kinds[row * width]
    if cellKind == 2 or cellKind == 3:
      if count < 4: order[count] = cellKind
      count += 1
  if count != 4:
    return false
  return order[0] == order[2] and order[1] == order[3] and order[0] != order[1]

proc colorReaches(height, width: int, kinds: seq[int], startCell, targetCell: int,
                  forbidden: seq[int]): bool =
  var seen = newSeq[bool](height * width)
  var queue = newSeq[int](height * width)
  var head = 0
  var tail = 0
  queue[0] = startCell
  tail = 1
  seen[startCell] = true
  for cell in forbidden:
    seen[cell] = true
  seen[startCell] = false
  while head < tail:
    let cell = queue[head]
    head += 1
    if cell == targetCell:
      return true
    let row = cell div width
    let column = cell mod width
    if row > 0:
      let nextCell = cell - width
      if not seen[nextCell] and kinds[nextCell] != 1:
        seen[nextCell] = true
        queue[tail] = nextCell
        tail += 1
    if row + 1 < height:
      let nextCell = cell + width
      if not seen[nextCell] and kinds[nextCell] != 1:
        seen[nextCell] = true
        queue[tail] = nextCell
        tail += 1
    if column > 0:
      let nextCell = cell - 1
      if not seen[nextCell] and kinds[nextCell] != 1:
        seen[nextCell] = true
        queue[tail] = nextCell
        tail += 1
    if column + 1 < width:
      let nextCell = cell + 1
      if not seen[nextCell] and kinds[nextCell] != 1:
        seen[nextCell] = true
        queue[tail] = nextCell
        tail += 1
  return false

proc solveGrid(height, width: int, kinds, twoCells, threeCells: seq[int]): int =
  if boundaryAlternates(height, width, kinds):
    return 0
  if not colorReaches(height, width, kinds, twoCells[0], twoCells[1], threeCells):
    return 0
  if not colorReaches(height, width, kinds, threeCells[0], threeCells[1], twoCells):
    return 0
  let upperBound = greedyBound(height, width, kinds, twoCells, threeCells)
  stateTableA.clearTable()
  stateTableB.clearTable()
  relax(stateTableA, 0'u64, 0)
  for row in 0 .. height - 1:
    for column in 0 .. width - 1:
      let cellKind = kinds[row * width + column]
      let rightOk = column + 1 < width
      let downOk = row + 1 < height
      stateTableB.clearTable()
      for rawSlot in stateTableA.slots:
        let entry = stateTableA.keys[rawSlot]
        let state = (entry and statePayloadMask) - 1'u64
        let cost = int(entry shr stateCostShift)
        let left = getSlot(state, width)
        let up = getSlot(state, column)
        if cellKind == 1:
          if left == 0 and up == 0:
            relax(stateTableB, state, cost)
        elif cellKind == 2 or cellKind == 3:
          let color = if cellKind == 2: unmatchedTwo else: unmatchedThree
          if left != 0 and up != 0:
            continue
          if left != 0 or up != 0:
            let code = if left != 0: left else: up
            let position = if left != 0: width else: column
            let cleared = setSlot(state, position, 0)
            if isPairCode(code):
              let other = pairPartner(position, code)
              relax(stateTableB, setSlot(cleared, other, color), cost)
            elif code == color:
              relax(stateTableB, cleared, cost)
          else:
            if rightOk and cost + 1 <= upperBound:
              relax(stateTableB, setSlot(state, width, color), cost + 1)
            if downOk and cost + 1 <= upperBound:
              relax(stateTableB, setSlot(state, column, color), cost + 1)
        elif left == 0 and up == 0:
          relax(stateTableB, state, cost)
          if rightOk and downOk and cost + 2 <= upperBound:
            relax(stateTableB, linkPair(state, width, column), cost + 2)
        elif left != 0 and up != 0:
          let cleared = setSlot(setSlot(state, width, 0), column, 0)
          let leftIsPair = isPairCode(left)
          let upIsPair = isPairCode(up)
          if leftIsPair and upIsPair:
            let leftPartner = pairPartner(width, left)
            let upPartner = pairPartner(column, up)
            if leftPartner == column:
              continue
            relax(stateTableB, linkPair(cleared, leftPartner, upPartner), cost)
          elif leftIsPair:
            if up != unmatchedTwo and up != unmatchedThree:
              continue
            relax(stateTableB, setSlot(cleared, pairPartner(width, left), up), cost)
          elif upIsPair:
            if left != unmatchedTwo and left != unmatchedThree:
              continue
            relax(stateTableB, setSlot(cleared, pairPartner(column, up), left), cost)
          elif left == up:
            relax(stateTableB, cleared, cost)
        else:
          let code = if left != 0: left else: up
          let position = if left != 0: width else: column
          let cleared = setSlot(state, position, 0)
          if isPairCode(code):
            let other = pairPartner(position, code)
            if rightOk and cost + 1 <= upperBound:
              relax(stateTableB, linkPair(cleared, other, width), cost + 1)
            if downOk and cost + 1 <= upperBound:
              relax(stateTableB, linkPair(cleared, other, column), cost + 1)
          else:
            if rightOk and cost + 1 <= upperBound:
              relax(stateTableB, setSlot(cleared, width, code), cost + 1)
            if downOk and cost + 1 <= upperBound:
              relax(stateTableB, setSlot(cleared, column, code), cost + 1)
      swap(stateTableA, stateTableB)
      if stateTableA.slots.len == 0:
        return 0
  for rawSlot in stateTableA.slots:
    let entry = stateTableA.keys[rawSlot]
    if (entry and statePayloadMask) == 1'u64:
      return int(entry shr stateCostShift)
  return 0

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0
var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

while scanPos < inputData.len:
  let gridHeight = nextInt(inputData, scanPos)
  let gridWidth = nextInt(inputData, scanPos)
  if gridHeight == 0 and gridWidth == 0:
    break
  var kinds = newSeq[int](gridHeight * gridWidth)
  var twoCount = 0
  var threeCount = 0
  for index in 0 .. gridHeight * gridWidth - 1:
    let cellValue = nextInt(inputData, scanPos)
    kinds[index] = cellValue
    if cellValue == 2:
      twoCount += 1
    elif cellValue == 3:
      threeCount += 1
  var twoCells = newSeq[int](0)
  var threeCells = newSeq[int](0)
  for index in 0 .. kinds.high:
    if kinds[index] == 2:
      twoCells.add index
    elif kinds[index] == 3:
      threeCells.add index
  var answer = 0
  if twoCount == 2 and threeCount == 2:
    answer = solveGrid(gridHeight, gridWidth, kinds, twoCells, threeCells)
  appendOutput($answer)
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
