{.push checks: off.}
{.passC: "-O3".}

const
  flushThreshold = 1 shl 18
  readChunkSize = 1 shl 18

type
  U128 = object
    hi: uint64
    lo: uint64

var
  inputData = ""
  inputLength = 0
  scanPos = 0
  outputBuffer = newStringOfCap(flushThreshold + 64)
  digitScratch: array[24, char]
  mergeStack: array[128, int]
  heapBen: seq[uint64]
  heapCost: seq[uint64]
  heapLeft: seq[int]
  heapRight: seq[int]
  heapDist: seq[int]
  heapCount = 0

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

proc nextUint64(): uint64 =
  while scanPos < inputLength and ord(inputData[scanPos]) <= 32:
    scanPos += 1
  var value: uint64 = 0
  while scanPos < inputLength:
    let code = ord(inputData[scanPos])
    if code < 48 or code > 57:
      break
    value = value * 10'u64 + uint64(code - 48)
    scanPos += 1
  return value

proc nextInt(): int =
  return int(nextUint64())

proc flushOutput() =
  if outputBuffer.len > 0:
    discard stdout.writeBuffer(addr outputBuffer[0], outputBuffer.len)
    outputBuffer.setLen(0)

proc appendUint64(value: uint64) =
  var remaining = value
  var digitCount = 0
  if remaining == 0'u64:
    outputBuffer.add('0')
    return
  while remaining > 0'u64:
    let q = remaining div 10'u64
    let r = remaining - q * 10'u64
    digitScratch[digitCount] = char(48 + int(r))
    digitCount += 1
    remaining = q
  while digitCount > 0:
    digitCount -= 1
    outputBuffer.add(digitScratch[digitCount])

proc appendCaseAnswer(caseIndex: int, answer: uint64) =
  outputBuffer.add('C')
  outputBuffer.add('a')
  outputBuffer.add('s')
  outputBuffer.add('e')
  outputBuffer.add(' ')
  outputBuffer.add('#')
  appendUint64(uint64(caseIndex))
  outputBuffer.add(':')
  outputBuffer.add(' ')
  appendUint64(answer)
  outputBuffer.add('\n')
  if outputBuffer.len >= flushThreshold:
    flushOutput()

proc mulU64(leftVal, rightVal: uint64): U128 =
  let aLo = leftVal and 0xFFFFFFFF'u64
  let aHi = leftVal shr 32
  let bLo = rightVal and 0xFFFFFFFF'u64
  let bHi = rightVal shr 32
  let p0 = aLo * bLo
  let p1 = aLo * bHi
  let p2 = aHi * bLo
  let p3 = aHi * bHi
  let midSum = (p0 shr 32) + (p1 and 0xFFFFFFFF'u64) + (p2 and 0xFFFFFFFF'u64)
  result.lo = (p0 and 0xFFFFFFFF'u64) or (midSum shl 32)
  result.hi = p3 + (p1 shr 32) + (p2 shr 32) + (midSum shr 32)

proc addU128(acc: var U128, delta: U128) =
  let newLo = acc.lo + delta.lo
  let carry = if newLo < acc.lo: 1'u64 else: 0'u64
  acc.lo = newLo
  acc.hi = acc.hi + delta.hi + carry

proc subU128(acc: var U128, delta: U128) =
  let borrow = if acc.lo < delta.lo: 1'u64 else: 0'u64
  acc.lo = acc.lo - delta.lo
  acc.hi = acc.hi - delta.hi - borrow

proc divU128ByU64(numerator: U128, divisor: uint64): U128 =
  if divisor == 1'u64:
    return numerator
  var rem: uint64 = 0
  var outHi: uint64 = 0
  var outLo: uint64 = 0
  for bitIndex in countdown(63, 0):
    let topBit = rem shr 63
    rem = (rem shl 1) or ((numerator.hi shr bitIndex) and 1'u64)
    if topBit != 0'u64 or rem >= divisor:
      rem = rem - divisor
      outHi = outHi or (1'u64 shl bitIndex)
  for bitIndex in countdown(63, 0):
    let topBit = rem shr 63
    rem = (rem shl 1) or ((numerator.lo shr bitIndex) and 1'u64)
    if topBit != 0'u64 or rem >= divisor:
      rem = rem - divisor
      outLo = outLo or (1'u64 shl bitIndex)
  result.hi = outHi
  result.lo = outLo

proc ratioLess(benA, costA, benB, costB: uint64): bool =
  let leftProd = mulU64(benA, costB)
  let rightProd = mulU64(benB, costA)
  if leftProd.hi != rightProd.hi:
    return leftProd.hi < rightProd.hi
  return leftProd.lo < rightProd.lo

proc ratioLessOrEqual(benA, costA, benB, costB: uint64): bool =
  let leftProd = mulU64(benA, costB)
  let rightProd = mulU64(benB, costA)
  if leftProd.hi != rightProd.hi:
    return leftProd.hi < rightProd.hi
  return leftProd.lo <= rightProd.lo

proc allocHeapNode(benVal, costVal: uint64): int =
  heapCount += 1
  if heapCount >= heapBen.len:
    let nextCap = heapCount + 1
    heapBen.setLen(nextCap)
    heapCost.setLen(nextCap)
    heapLeft.setLen(nextCap)
    heapRight.setLen(nextCap)
    heapDist.setLen(nextCap)
  heapBen[heapCount] = benVal
  heapCost[heapCount] = costVal
  heapLeft[heapCount] = 0
  heapRight[heapCount] = 0
  heapDist[heapCount] = 1
  return heapCount

proc mergeHeaps(firstId, secondId: int): int =
  if firstId == 0:
    return secondId
  if secondId == 0:
    return firstId
  var rootId = firstId
  var otherId = secondId
  if ratioLess(heapBen[otherId], heapCost[otherId], heapBen[rootId], heapCost[rootId]):
    swap(rootId, otherId)
  var stackTop = 0
  while true:
    mergeStack[stackTop] = rootId
    stackTop += 1
    let rightId = heapRight[rootId]
    if rightId == 0:
      heapRight[rootId] = otherId
      break
    if ratioLess(heapBen[otherId], heapCost[otherId], heapBen[rightId], heapCost[rightId]):
      heapRight[rootId] = otherId
      rootId = otherId
      otherId = rightId
    else:
      rootId = rightId
  while stackTop > 0:
    stackTop -= 1
    let nodeId = mergeStack[stackTop]
    let leftId = heapLeft[nodeId]
    let rightId = heapRight[nodeId]
    if heapDist[leftId] < heapDist[rightId]:
      heapLeft[nodeId] = rightId
      heapRight[nodeId] = leftId
    heapDist[nodeId] = heapDist[heapRight[nodeId]] + 1
  return mergeStack[0]

proc main() =
  loadInput()
  if inputLength == 0:
    return
  heapBen = newSeq[uint64](1024)
  heapCost = newSeq[uint64](1024)
  heapLeft = newSeq[int](1024)
  heapRight = newSeq[int](1024)
  heapDist = newSeq[int](1024)

  var benefit = newSeq[uint64](1005)
  var cost = newSeq[uint64](1005)
  var headEdge = newSeq[int](1005)
  var edgeTo = newSeq[int](1005)
  var edgeNext = newSeq[int](1005)
  var edgeAmt = newSeq[uint64](1005)
  var seenStamp = newSeq[int](1005)
  var seenEdge = newSeq[int](1005)
  var copies = newSeq[uint64](1005)
  var order = newSeq[int](1005)
  var heapRoot = newSeq[int](1005)
  var heapSumBC = newSeq[U128](1005)

  let caseCount = nextInt()
  var stamp = 0
  for caseIndex in 1..caseCount:
    let weaponCount = nextInt()
    if weaponCount + 2 > benefit.len:
      let newCap = weaponCount + 2
      benefit.setLen(newCap)
      cost.setLen(newCap)
      headEdge.setLen(newCap)
      seenStamp.setLen(newCap)
      seenEdge.setLen(newCap)
      copies.setLen(newCap)
      order.setLen(newCap)
      heapRoot.setLen(newCap)
      heapSumBC.setLen(newCap)

    for idx in 1..weaponCount:
      headEdge[idx] = 0
    var edgeCount = 0

    for weaponId in 1..weaponCount:
      benefit[weaponId] = nextUint64()
      cost[weaponId] = nextUint64()
      let reqCount = nextInt()
      stamp += 1
      if edgeCount + reqCount + 2 > edgeTo.len:
        let newEdgeCap = edgeCount + reqCount + 16
        edgeTo.setLen(newEdgeCap)
        edgeNext.setLen(newEdgeCap)
        edgeAmt.setLen(newEdgeCap)
      for reqPos in 1..reqCount:
        let childId = nextInt()
        let amount = nextUint64()
        if amount == 0'u64:
          continue
        if seenStamp[childId] == stamp:
          let existingEdge = seenEdge[childId]
          edgeAmt[existingEdge] += amount
        else:
          edgeCount += 1
          edgeTo[edgeCount] = childId
          edgeAmt[edgeCount] = amount
          edgeNext[edgeCount] = headEdge[weaponId]
          headEdge[weaponId] = edgeCount
          seenStamp[childId] = stamp
          seenEdge[childId] = edgeCount

    var orderLen = 1
    order[0] = 1
    copies[1] = 1'u64
    var readIdx = 0
    while readIdx < orderLen:
      let parentId = order[readIdx]
      readIdx += 1
      var edgeId = headEdge[parentId]
      while edgeId != 0:
        let childId = edgeTo[edgeId]
        copies[childId] = copies[parentId] * edgeAmt[edgeId]
        order[orderLen] = childId
        orderLen += 1
        edgeId = edgeNext[edgeId]

    heapCount = 0
    var totalAnswer: uint64 = 0
    for pos in countdown(orderLen - 1, 0):
      let weaponId = order[pos]
      let myCopies = copies[weaponId]
      var curBen = myCopies * benefit[weaponId]
      var curCost = myCopies * cost[weaponId]
      var combinedHeap = 0
      var combinedSumBC: U128
      combinedSumBC.hi = 0'u64
      combinedSumBC.lo = 0'u64

      var edgeId = headEdge[weaponId]
      while edgeId != 0:
        let childId = edgeTo[edgeId]
        let amount = edgeAmt[edgeId]
        if amount >= 2'u64:
          let pairs = (amount * (amount - 1'u64)) shr 1
          let childCopies = copies[childId]
          let perCopy = divU128ByU64(divU128ByU64(heapSumBC[childId], childCopies), childCopies)
          totalAnswer += (perCopy.lo * pairs) * myCopies
        combinedHeap = mergeHeaps(combinedHeap, heapRoot[childId])
        addU128(combinedSumBC, heapSumBC[childId])
        edgeId = edgeNext[edgeId]

      if weaponId == 1:
        while combinedHeap != 0:
          let topId = combinedHeap
          combinedHeap = mergeHeaps(heapLeft[topId], heapRight[topId])
          totalAnswer += heapBen[topId] * curCost
          curBen += heapBen[topId]
          curCost += heapCost[topId]
      else:
        while combinedHeap != 0 and ratioLessOrEqual(heapBen[combinedHeap], heapCost[combinedHeap], curBen, curCost):
          let topId = combinedHeap
          combinedHeap = mergeHeaps(heapLeft[topId], heapRight[topId])
          let topBen = heapBen[topId]
          let topCost = heapCost[topId]
          subU128(combinedSumBC, mulU64(topBen, topCost))
          let crossTerm = divU128ByU64(mulU64(topBen, curCost), myCopies)
          totalAnswer += crossTerm.lo
          curBen += topBen
          curCost += topCost
        let selfNode = allocHeapNode(curBen, curCost)
        combinedHeap = mergeHeaps(combinedHeap, selfNode)
        addU128(combinedSumBC, mulU64(curBen, curCost))
        heapRoot[weaponId] = combinedHeap
        heapSumBC[weaponId] = combinedSumBC

    appendCaseAnswer(caseIndex, totalAnswer)

  flushOutput()

main()
