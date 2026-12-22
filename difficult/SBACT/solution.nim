{.push checks: off, stackTrace: off, lineTrace: off, assertions: off.}
{.passC: "-O3".}

const maxSide = 100
const maxCells = maxSide * maxSide
const maxHeap = maxCells * 6
const maxBuckets = 1024
const flushBlockBytes = 1 shl 16
const infinity = high(int64) div 4

var inputData = readAll(stdin)
inputData.add '\0'
var scanPos = 0

proc nextInt64(): int64 =
  let data = inputData
  var pos = scanPos
  while uint8(data[pos]) - 48'u8 > 9'u8 and data[pos] != '-':
    inc pos
  var negative = false
  if data[pos] == '-':
    negative = true
    inc pos
  var value: int64 = 0
  while uint8(data[pos]) - 48'u8 <= 9'u8:
    value = value * 10 + int64(int(data[pos]) - 48)
    inc pos
  scanPos = pos
  if negative: -value else: value

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

var population: array[maxCells, int64]
var distance: array[maxCells, int64]
var weight: array[maxCells, int64]
var assigned: array[maxCells, bool]
var heapNode: array[maxHeap, int32]
var heapKey: array[maxHeap, int64]
var heapLen = 0
var bucketHead: array[maxBuckets, int32]
var nextInBucket: array[maxCells, int32]
var pending = 0
var eventDistance: array[maxCells, int64]
var eventCount: array[maxCells, int32]
var eventLen = 0
var momentCount: int64 = 0
var momentSum: int64 = 0

proc assignCell(cell: int, moment: int64) =
  if not assigned[cell]:
    assigned[cell] = true
    inc momentCount
    momentSum += moment
    if eventLen > 0 and eventDistance[eventLen - 1] == moment:
      inc eventCount[eventLen - 1]
    else:
      eventDistance[eventLen] = moment
      eventCount[eventLen] = 1
      inc eventLen

proc assignNeighborhood(cell: int, side: int, moment: int64) =
  assignCell(cell, moment)
  let row = cell div side
  let column = cell mod side
  if row > 0:
    assignCell(cell - side, moment)
  if row + 1 < side:
    assignCell(cell + side, moment)
  if column > 0:
    assignCell(cell - 1, moment)
  if column + 1 < side:
    assignCell(cell + 1, moment)

proc heapPush(node: int32, key: int64) =
  var index = heapLen
  inc heapLen
  heapNode[index] = node
  heapKey[index] = key
  while index > 0:
    let parent = (index - 1) shr 1
    if heapKey[parent] <= heapKey[index]:
      break
    let swapNode = heapNode[parent]
    heapNode[parent] = heapNode[index]
    heapNode[index] = swapNode
    let swapKey = heapKey[parent]
    heapKey[parent] = heapKey[index]
    heapKey[index] = swapKey
    index = parent

proc heapPop(): int32 =
  result = heapNode[0]
  dec heapLen
  heapNode[0] = heapNode[heapLen]
  heapKey[0] = heapKey[heapLen]
  var index = 0
  while true:
    let left = index * 2 + 1
    if left >= heapLen:
      break
    var child = left
    let right = left + 1
    if right < heapLen and heapKey[right] < heapKey[left]:
      child = right
    if heapKey[index] <= heapKey[child]:
      break
    let swapNode = heapNode[index]
    heapNode[index] = heapNode[child]
    heapNode[child] = swapNode
    let swapKey = heapKey[index]
    heapKey[index] = heapKey[child]
    heapKey[child] = swapKey
    index = child

proc answerCandidate(target: int64, initialTotal: int64): int64 =
  let needed = target - initialTotal + momentSum
  result = needed div momentCount
  if result * momentCount < needed:
    inc result

let testCount = nextInt64()

for _ in 0 ..< testCount:
  if scanPos >= inputData.len - 1:
    break
  let side = int(nextInt64())
  let threshold = nextInt64()
  let target = nextInt64()
  let cellCount = side * side
  var initialTotal: int64 = 0
  for index in 0 ..< cellCount:
    let value = nextInt64()
    population[index] = value
    if initialTotal < target:
      let remaining = target - initialTotal
      if value >= remaining:
        initialTotal = target
      else:
        initialTotal += value
  if initialTotal >= target:
    appendOutput "0\n"
    continue
  var hasSource = false
  var maxWeight: int64 = 0
  for index in 0 ..< cellCount:
    distance[index] = infinity
    assigned[index] = false
    if population[index] >= threshold:
      weight[index] = 0
    else:
      weight[index] = threshold - population[index]
      if weight[index] > maxWeight:
        maxWeight = weight[index]
  for index in 0 ..< cellCount:
    if weight[index] == 0:
      distance[index] = 0
      hasSource = true
  if not hasSource:
    appendOutput "Not possible\n"
    continue
  eventLen = 0
  momentCount = 0
  momentSum = 0
  if maxWeight < maxBuckets and cellCount >= 256:
    var mask = 1
    while int64(mask) <= maxWeight:
      mask = mask shl 1
    for slot in 0 ..< mask:
      bucketHead[slot] = -1
    pending = 0
    for index in 0 ..< cellCount:
      if distance[index] == 0:
        nextInBucket[index] = bucketHead[0]
        bucketHead[0] = int32(index)
        inc pending
    var currentDistance: int64 = 0
    while pending > 0:
      let slot = int(currentDistance) and (mask - 1)
      if bucketHead[slot] < 0:
        inc currentDistance
        continue
      let node = int(bucketHead[slot])
      bucketHead[slot] = nextInBucket[node]
      dec pending
      if distance[node] != currentDistance:
        continue
      assignNeighborhood(node, side, currentDistance)
      if answerCandidate(target, initialTotal) <= currentDistance:
        break
      let row = node div side
      let column = node mod side
      var candidate: int64
      if row > 0:
        let other = node - side
        candidate = currentDistance + weight[other]
        if candidate < distance[other]:
          distance[other] = candidate
          let otherSlot = int(candidate) and (mask - 1)
          nextInBucket[other] = bucketHead[otherSlot]
          bucketHead[otherSlot] = int32(other)
          inc pending
      if row + 1 < side:
        let other = node + side
        candidate = currentDistance + weight[other]
        if candidate < distance[other]:
          distance[other] = candidate
          let otherSlot = int(candidate) and (mask - 1)
          nextInBucket[other] = bucketHead[otherSlot]
          bucketHead[otherSlot] = int32(other)
          inc pending
      if column > 0:
        let other = node - 1
        candidate = currentDistance + weight[other]
        if candidate < distance[other]:
          distance[other] = candidate
          let otherSlot = int(candidate) and (mask - 1)
          nextInBucket[other] = bucketHead[otherSlot]
          bucketHead[otherSlot] = int32(other)
          inc pending
      if column + 1 < side:
        let other = node + 1
        candidate = currentDistance + weight[other]
        if candidate < distance[other]:
          distance[other] = candidate
          let otherSlot = int(candidate) and (mask - 1)
          nextInBucket[other] = bucketHead[otherSlot]
          bucketHead[otherSlot] = int32(other)
          inc pending
  else:
    heapLen = 0
    for index in 0 ..< cellCount:
      if distance[index] == 0:
        heapPush(int32(index), 0)
    while heapLen > 0:
      let currentDistance = heapKey[0]
      let node = int(heapPop())
      if distance[node] != currentDistance:
        continue
      assignNeighborhood(node, side, currentDistance)
      if answerCandidate(target, initialTotal) <= currentDistance:
        break
      let row = node div side
      let column = node mod side
      var candidate: int64
      if row > 0:
        let other = node - side
        candidate = currentDistance + weight[other]
        if candidate < distance[other]:
          distance[other] = candidate
          heapPush(int32(other), candidate)
      if row + 1 < side:
        let other = node + side
        candidate = currentDistance + weight[other]
        if candidate < distance[other]:
          distance[other] = candidate
          heapPush(int32(other), candidate)
      if column > 0:
        let other = node - 1
        candidate = currentDistance + weight[other]
        if candidate < distance[other]:
          distance[other] = candidate
          heapPush(int32(other), candidate)
      if column + 1 < side:
        let other = node + 1
        candidate = currentDistance + weight[other]
        if candidate < distance[other]:
          distance[other] = candidate
          heapPush(int32(other), candidate)
  var count: int64 = 0
  var prefixSum: int64 = 0
  var candidate: int64 = 0
  var answer: int64 = 0
  var solved = false
  for event in 0 ..< eventLen:
    let moment = eventDistance[event]
    if count > 0 and candidate <= moment:
      answer = candidate
      solved = true
      break
    count += int64(eventCount[event])
    prefixSum += int64(eventCount[event]) * moment
    let needed = target - initialTotal + prefixSum
    candidate = needed div count
    if candidate * count < needed:
      inc candidate
  if not solved:
    answer = candidate
  appendOutput $answer
  appendOutput "\n"

stdout.write outputBuffer
