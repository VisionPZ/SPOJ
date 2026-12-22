{.push checks: off.}
{.passC: "-O3".}

const
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  initialJunctionCap = 64
  initialStreetCap = 2048
  impossibleMessage = "Round trip does not exist.\n\n"

type
  EdgeLink = object
    targetJunction: int
    streetId: int

proc readNextInt(inputData: string; scanPos: var int; value: var int): bool {.inline.} =
  let totalLen = inputData.len
  while scanPos < totalLen and int(inputData[scanPos]) <= 32:
    inc scanPos
  if scanPos >= totalLen:
    return false
  var parsed = 0
  while scanPos < totalLen:
    let ch = inputData[scanPos]
    if ch < '0' or ch > '9':
      break
    parsed = parsed * 10 + (int(ch) - firstDigitValue)
    inc scanPos
  value = parsed
  true

proc solve() =
  var inputData = ""
  var lineBuffer = ""
  while readLine(stdin, lineBuffer):
    inputData.add(lineBuffer)
    inputData.add('\n')

  var scanPos = 0
  var blockStamp = 0
  var junctionCap = initialJunctionCap
  var streetCap = initialStreetCap

  var degreeCount = newSeq[int](junctionCap)
  var nextEdgeIndex = newSeq[int](junctionCap)
  var adjLists = newSeq[seq[EdgeLink]](junctionCap)

  var streetFirst = newSeq[int](streetCap)
  var streetSecond = newSeq[int](streetCap)
  var streetPresent = newSeq[int](streetCap)
  var streetUsed = newSeq[int](streetCap)

  var nodeStack = newSeqOfCap[int](initialStreetCap)
  var edgeStack = newSeqOfCap[int](initialStreetCap)
  var routeOrder = newSeqOfCap[int](initialStreetCap)
  var outputBuffer = newStringOfCap(flushBlockBytes + 16384)

  while true:
    var curFirst = 0
    var curSecond = 0
    if not readNextInt(inputData, scanPos, curFirst):
      break
    if not readNextInt(inputData, scanPos, curSecond):
      break
    if curFirst == 0 and curSecond == 0:
      break

    inc blockStamp
    let startJunction = if curFirst < curSecond: curFirst else: curSecond
    var edgeCount = 0
    var maxJunction = 0
    var minStreet = high(int)
    var maxStreet = 0

    while true:
      var streetId = 0
      if not readNextInt(inputData, scanPos, streetId):
        break

      let neededJunction = if curFirst > curSecond: curFirst else: curSecond
      if neededJunction >= junctionCap:
        var nextCap = junctionCap
        while nextCap <= neededJunction:
          nextCap = nextCap * 2
        degreeCount.setLen(nextCap)
        nextEdgeIndex.setLen(nextCap)
        adjLists.setLen(nextCap)
        junctionCap = nextCap

      if streetId >= streetCap:
        var nextCap = streetCap
        while nextCap <= streetId:
          nextCap = nextCap * 2
        streetFirst.setLen(nextCap)
        streetSecond.setLen(nextCap)
        streetPresent.setLen(nextCap)
        streetUsed.setLen(nextCap)
        streetCap = nextCap

      streetFirst[streetId] = curFirst
      streetSecond[streetId] = curSecond
      streetPresent[streetId] = blockStamp
      inc edgeCount

      if neededJunction > maxJunction:
        maxJunction = neededJunction
      if streetId < minStreet:
        minStreet = streetId
      if streetId > maxStreet:
        maxStreet = streetId

      if curFirst == curSecond:
        degreeCount[curFirst] += 2
      else:
        inc degreeCount[curFirst]
        inc degreeCount[curSecond]

      if not readNextInt(inputData, scanPos, curFirst):
        break
      if not readNextInt(inputData, scanPos, curSecond):
        break
      if curFirst == 0 and curSecond == 0:
        break

    var allEven = true
    for junction in 1 .. maxJunction:
      if (degreeCount[junction] and 1) != 0:
        allEven = false
        break

    routeOrder.setLen(0)
    if allEven and edgeCount > 0:
      for streetId in minStreet .. maxStreet:
        if streetPresent[streetId] == blockStamp:
          let endpointA = streetFirst[streetId]
          let endpointB = streetSecond[streetId]
          adjLists[endpointA].add(EdgeLink(targetJunction: endpointB, streetId: streetId))
          if endpointA != endpointB:
            adjLists[endpointB].add(EdgeLink(targetJunction: endpointA, streetId: streetId))

      nodeStack.setLen(0)
      edgeStack.setLen(0)
      nodeStack.add(startJunction)
      edgeStack.add(0)

      while nodeStack.len > 0:
        let currentNode = nodeStack[nodeStack.len - 1]
        var listIndex = nextEdgeIndex[currentNode]
        let listLen = adjLists[currentNode].len
        var advanced = false
        while listIndex < listLen:
          let edge = adjLists[currentNode][listIndex]
          inc listIndex
          if streetUsed[edge.streetId] != blockStamp:
            streetUsed[edge.streetId] = blockStamp
            nextEdgeIndex[currentNode] = listIndex
            nodeStack.add(edge.targetJunction)
            edgeStack.add(edge.streetId)
            advanced = true
            break
        if not advanced:
          nextEdgeIndex[currentNode] = listIndex
          nodeStack.setLen(nodeStack.len - 1)
          let enteredStreet = edgeStack[edgeStack.len - 1]
          edgeStack.setLen(edgeStack.len - 1)
          if enteredStreet != 0:
            routeOrder.add(enteredStreet)

    if allEven and routeOrder.len == edgeCount:
      var pos = routeOrder.len - 1
      while pos >= 0:
        outputBuffer.add($routeOrder[pos])
        if pos > 0:
          outputBuffer.add(' ')
        dec pos
      outputBuffer.add('\n')
      outputBuffer.add('\n')
    else:
      outputBuffer.add(impossibleMessage)

    for junction in 1 .. maxJunction:
      degreeCount[junction] = 0
      nextEdgeIndex[junction] = 0
      adjLists[junction].setLen(0)

    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)

  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

solve()
