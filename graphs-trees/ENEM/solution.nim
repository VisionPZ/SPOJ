{.push checks: off.}
{.passC: "-O3".}

const
  flushThreshold = 1 shl 18
  readChunkSize = 1 shl 18
  maxFighters = 60
  canceledText = "The meeting will be canceled\n"

var
  inputData = ""
  inputLength = 0
  scanPos = 0
  outputBuffer = newStringOfCap(flushThreshold + 64)
  digitScratch: array[24, char]
  adjacency: array[maxFighters, uint64]
  sideMask: array[2, uint64]
  bfsQueue: array[maxFighters, int]
  leftNodes: array[maxFighters, int]
  matchRight: array[maxFighters, int]
  visitedRightMask: uint64
  freeRightMask: uint64

proc loadInput() =
  var totalRead = 0
  while true:
    inputData.setLen(totalRead + readChunkSize)
    let got = stdin.readBuffer(addr inputData[totalRead], readChunkSize)
    totalRead += got
    if got < readChunkSize:
      break
  inputData.setLen(totalRead)
  inputLength = totalRead

proc readNextInt(value: var int): bool =
  while scanPos < inputLength and ord(inputData[scanPos]) <= 32:
    scanPos += 1
  if scanPos >= inputLength:
    return false
  var acc = 0
  while scanPos < inputLength:
    let code = ord(inputData[scanPos])
    if code < 48 or code > 57:
      break
    acc = acc * 10 + (code - 48)
    scanPos += 1
  value = acc
  return true

proc flushOutput() =
  if outputBuffer.len > 0:
    discard stdout.writeBuffer(addr outputBuffer[0], outputBuffer.len)
    outputBuffer.setLen(0)

proc appendCanceled() =
  for ch in canceledText:
    outputBuffer.add(ch)
  if outputBuffer.len >= flushThreshold:
    flushOutput()

proc appendIntLine(value: int) =
  var remaining = value
  var digitCount = 0
  if remaining == 0:
    outputBuffer.add('0')
  else:
    while remaining > 0:
      let q = remaining div 10
      let r = remaining - q * 10
      digitScratch[digitCount] = char(48 + r)
      digitCount += 1
      remaining = q
    while digitCount > 0:
      digitCount -= 1
      outputBuffer.add(digitScratch[digitCount])
  outputBuffer.add('\n')
  if outputBuffer.len >= flushThreshold:
    flushOutput()

proc lowestBitIndex(singleBit: uint64): int =
  var idx = 0
  var bits = singleBit
  if (bits and 0x00000000FFFFFFFF'u64) == 0'u64:
    idx += 32
    bits = bits shr 32
  if (bits and 0x000000000000FFFF'u64) == 0'u64:
    idx += 16
    bits = bits shr 16
  if (bits and 0x00000000000000FF'u64) == 0'u64:
    idx += 8
    bits = bits shr 8
  if (bits and 0x000000000000000F'u64) == 0'u64:
    idx += 4
    bits = bits shr 4
  if (bits and 0x0000000000000003'u64) == 0'u64:
    idx += 2
    bits = bits shr 2
  if (bits and 0x0000000000000001'u64) == 0'u64:
    idx += 1
  return idx

proc countBits(mask: uint64): int =
  var bits = mask
  var total = 0
  while bits != 0'u64:
    bits = bits and (bits - 1'u64)
    total += 1
  return total

proc tryAugment(leftVertex: int): bool =
  var direct = adjacency[leftVertex] and freeRightMask
  if direct != 0'u64:
    let low = direct and (0'u64 - direct)
    let rightVertex = lowestBitIndex(low)
    freeRightMask = freeRightMask xor low
    visitedRightMask = visitedRightMask or low
    matchRight[rightVertex] = leftVertex
    return true
  var candidates = adjacency[leftVertex] and (not visitedRightMask)
  while candidates != 0'u64:
    let low = candidates and (0'u64 - candidates)
    candidates = candidates xor low
    if (visitedRightMask and low) != 0'u64:
      continue
    visitedRightMask = visitedRightMask or low
    let rightVertex = lowestBitIndex(low)
    if tryAugment(matchRight[rightVertex]):
      matchRight[rightVertex] = leftVertex
      return true
  return false

proc solveCase(fighterCount: int, relationCount: int) =
  for i in 0 ..< fighterCount:
    adjacency[i] = 0'u64
    matchRight[i] = -1
  var isBipartite = true
  for i in 0 ..< relationCount:
    var a = 0
    var b = 0
    if not readNextInt(a):
      return
    if not readNextInt(b):
      return
    if a == b:
      isBipartite = false
    let bitA = 1'u64 shl a
    let bitB = 1'u64 shl b
    adjacency[a] = adjacency[a] or bitB
    adjacency[b] = adjacency[b] or bitA
  if not isBipartite:
    appendCanceled()
    return
  sideMask[0] = 0'u64
  sideMask[1] = 0'u64
  var visitedMask = 0'u64
  for start in 0 ..< fighterCount:
    let startBit = 1'u64 shl start
    if (visitedMask and startBit) != 0'u64:
      continue
    if adjacency[start] == 0'u64:
      visitedMask = visitedMask or startBit
      continue
    var head = 0
    var tail = 0
    bfsQueue[tail] = start
    tail += 1
    visitedMask = visitedMask or startBit
    sideMask[0] = sideMask[0] or startBit
    while head < tail:
      let node = bfsQueue[head]
      head += 1
      let nodeBit = 1'u64 shl node
      let nodeSide = (if (sideMask[0] and nodeBit) != 0'u64: 0 else: 1)
      let otherSide = 1 - nodeSide
      let neighbors = adjacency[node]
      if (neighbors and sideMask[nodeSide]) != 0'u64:
        isBipartite = false
        break
      var unvisited = neighbors and (not visitedMask)
      while unvisited != 0'u64:
        let low = unvisited and (0'u64 - unvisited)
        unvisited = unvisited xor low
        visitedMask = visitedMask or low
        sideMask[otherSide] = sideMask[otherSide] or low
        bfsQueue[tail] = lowestBitIndex(low)
        tail += 1
    if not isBipartite:
      break
  if not isBipartite:
    appendCanceled()
    return
  var leftMask = sideMask[0]
  var rightMask = sideMask[1]
  if countBits(leftMask) > countBits(rightMask):
    let tmp = leftMask
    leftMask = rightMask
    rightMask = tmp
  var leftCount = 0
  var iterMask = leftMask
  while iterMask != 0'u64:
    let low = iterMask and (0'u64 - iterMask)
    iterMask = iterMask xor low
    leftNodes[leftCount] = lowestBitIndex(low)
    leftCount += 1
  freeRightMask = rightMask
  var matched = 0
  var remainingCount = 0
  for i in 0 ..< leftCount:
    let leftVertex = leftNodes[i]
    let direct = adjacency[leftVertex] and freeRightMask
    if direct != 0'u64:
      let low = direct and (0'u64 - direct)
      let rightVertex = lowestBitIndex(low)
      freeRightMask = freeRightMask xor low
      matchRight[rightVertex] = leftVertex
      matched += 1
    else:
      leftNodes[remainingCount] = leftVertex
      remainingCount += 1
  for i in 0 ..< remainingCount:
    visitedRightMask = 0'u64
    if tryAugment(leftNodes[i]):
      matched += 1
  appendIntLine(matched)

proc main() =
  loadInput()
  var fighterCount = 0
  var relationCount = 0
  while readNextInt(fighterCount) and readNextInt(relationCount):
    if fighterCount == 0 and relationCount == 0:
      break
    solveCase(fighterCount, relationCount)
  flushOutput()

main()
