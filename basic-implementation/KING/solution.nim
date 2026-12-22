{.push checks: off.}
{.passC: "-O3".}

const
  readChunkBytes = 1 shl 16
  flushBlockBytes = 1 shl 18
  firstDigitCode = 48
  lastDigitCode = 57
  initialCandidateCap = 1024

proc readAllInput(): string =
  var inputData = newString(0)
  var readChunk = newString(readChunkBytes)
  while true:
    let bytesRead = stdin.readBuffer(addr readChunk[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let previousLen = inputData.len
    inputData.setLen(previousLen + bytesRead)
    copyMem(addr inputData[previousLen], addr readChunk[0], bytesRead)
  result = inputData

proc nextInteger(inputData: string, scanPos: var int): int =
  let totalBytes = inputData.len
  while scanPos < totalBytes and ord(inputData[scanPos]) <= 32:
    scanPos += 1
  if scanPos >= totalBytes:
    return -1
  var parsedValue = 0
  while scanPos < totalBytes:
    let digitCode = ord(inputData[scanPos])
    if digitCode < firstDigitCode or digitCode > lastDigitCode:
      break
    parsedValue = parsedValue * 10 + (digitCode - firstDigitCode)
    scanPos += 1
  result = parsedValue

proc nextConstraintLiteral(inputData: string, scanPos: var int): int =
  let totalBytes = inputData.len
  while scanPos < totalBytes and ord(inputData[scanPos]) <= 32:
    scanPos += 1
  if scanPos >= totalBytes:
    return -1
  let kindChar = inputData[scanPos]
  scanPos += 1
  let isUnreliable = (kindChar == 'U')
  let candidateId = nextInteger(inputData, scanPos)
  if candidateId < 0:
    return -1
  result = candidateId shl 1
  if isUnreliable:
    result = result or 1

proc solveAll() =
  let inputData = readAllInput()
  var scanPos = 0
  var outputBuffer = newString(0)

  var initialNodes = initialCandidateCap shl 1
  var headEdge = newSeq[int](initialNodes)
  var discoveryTime = newSeq[int](initialNodes)
  var lowLink = newSeq[int](initialNodes)
  var componentId = newSeq[int](initialNodes)
  var onTarjanStack = newSeq[bool](initialNodes)
  var tarjanStack = newSeq[int](initialNodes)
  var dfsNodeStack = newSeq[int](initialNodes)
  var dfsEdgeStack = newSeq[int](initialNodes)

  var edgeTarget = newSeq[int](initialNodes)
  var edgeNext = newSeq[int](initialNodes)
  var firstLiterals = newSeq[int](initialCandidateCap)
  var secondLiterals = newSeq[int](initialCandidateCap)

  while true:
    let citizenCount = nextInteger(inputData, scanPos)
    if citizenCount <= 0:
      break

    if citizenCount > firstLiterals.len:
      firstLiterals.setLen(citizenCount)
      secondLiterals.setLen(citizenCount)

    var highestCandidate = citizenCount - 1
    for citizenIdx in 0 ..< citizenCount:
      let firstLit = nextConstraintLiteral(inputData, scanPos)
      let secondLit = nextConstraintLiteral(inputData, scanPos)
      firstLiterals[citizenIdx] = firstLit
      secondLiterals[citizenIdx] = secondLit
      let firstCandidate = firstLit shr 1
      let secondCandidate = secondLit shr 1
      if firstCandidate > highestCandidate:
        highestCandidate = firstCandidate
      if secondCandidate > highestCandidate:
        highestCandidate = secondCandidate

    let nodeCount = (highestCandidate + 1) shl 1
    if nodeCount > headEdge.len:
      headEdge.setLen(nodeCount)
      discoveryTime.setLen(nodeCount)
      lowLink.setLen(nodeCount)
      componentId.setLen(nodeCount)
      onTarjanStack.setLen(nodeCount)
      tarjanStack.setLen(nodeCount)
      dfsNodeStack.setLen(nodeCount)
      dfsEdgeStack.setLen(nodeCount)

    let totalEdgesNeeded = citizenCount shl 1
    if totalEdgesNeeded > edgeTarget.len:
      edgeTarget.setLen(totalEdgesNeeded)
      edgeNext.setLen(totalEdgesNeeded)

    for nodeIdx in 0 ..< nodeCount:
      headEdge[nodeIdx] = -1
      discoveryTime[nodeIdx] = 0
      componentId[nodeIdx] = 0
      onTarjanStack[nodeIdx] = false

    var edgeCount = 0
    for citizenIdx in 0 ..< citizenCount:
      let firstLit = firstLiterals[citizenIdx]
      let secondLit = secondLiterals[citizenIdx]
      let negFirst = firstLit xor 1
      let negSecond = secondLit xor 1

      edgeTarget[edgeCount] = secondLit
      edgeNext[edgeCount] = headEdge[negFirst]
      headEdge[negFirst] = edgeCount
      edgeCount += 1

      edgeTarget[edgeCount] = firstLit
      edgeNext[edgeCount] = headEdge[negSecond]
      headEdge[negSecond] = edgeCount
      edgeCount += 1

    var visitCounter = 0
    var sccCount = 0
    var tarjanTop = 0
    var dfsTop = 0

    for startNode in 0 ..< nodeCount:
      if discoveryTime[startNode] != 0:
        continue
      visitCounter += 1
      discoveryTime[startNode] = visitCounter
      lowLink[startNode] = visitCounter
      tarjanStack[tarjanTop] = startNode
      tarjanTop += 1
      onTarjanStack[startNode] = true
      dfsNodeStack[dfsTop] = startNode
      dfsEdgeStack[dfsTop] = headEdge[startNode]
      dfsTop += 1

      while dfsTop > 0:
        let frameIdx = dfsTop - 1
        let currentNode = dfsNodeStack[frameIdx]
        let edgeIdx = dfsEdgeStack[frameIdx]
        if edgeIdx != -1:
          dfsEdgeStack[frameIdx] = edgeNext[edgeIdx]
          let neighborNode = edgeTarget[edgeIdx]
          if discoveryTime[neighborNode] == 0:
            visitCounter += 1
            discoveryTime[neighborNode] = visitCounter
            lowLink[neighborNode] = visitCounter
            tarjanStack[tarjanTop] = neighborNode
            tarjanTop += 1
            onTarjanStack[neighborNode] = true
            dfsNodeStack[dfsTop] = neighborNode
            dfsEdgeStack[dfsTop] = headEdge[neighborNode]
            dfsTop += 1
          elif onTarjanStack[neighborNode]:
            if discoveryTime[neighborNode] < lowLink[currentNode]:
              lowLink[currentNode] = discoveryTime[neighborNode]
        else:
          dfsTop -= 1
          if dfsTop > 0:
            let parentNode = dfsNodeStack[dfsTop - 1]
            if lowLink[currentNode] < lowLink[parentNode]:
              lowLink[parentNode] = lowLink[currentNode]
          if lowLink[currentNode] == discoveryTime[currentNode]:
            sccCount += 1
            while true:
              tarjanTop -= 1
              let memberNode = tarjanStack[tarjanTop]
              onTarjanStack[memberNode] = false
              componentId[memberNode] = sccCount
              if memberNode == currentNode:
                break

    var isSatisfiable = true
    for candidateIdx in 0 .. highestCandidate:
      let posNode = candidateIdx shl 1
      if componentId[posNode] == componentId[posNode or 1]:
        isSatisfiable = false
        break

    if isSatisfiable:
      outputBuffer.add('Y')
    else:
      outputBuffer.add('N')
    outputBuffer.add('\n')

    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)

  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

solveAll()
