{.push checks: off.}
{.passC: "-O3".}

const
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  initialInputCap = 1 shl 20
  initialRoundCap = 10005
  initialRuleCap = 10005
  nextItemTable = [0, 2, 3, 1]

var
  inputData = newString(initialInputCap)
  inputBytes = 0
  scanPos = 0
  outputBuffer = newStringOfCap(flushBlockBytes)
  bobChoice: seq[int8]
  headEdge: seq[int32]
  edgeTarget: seq[int32]
  edgeNext: seq[int32]
  discOrder: seq[int32]
  lowLink: seq[int32]
  compId: seq[int32]
  inStack: seq[bool]
  tarjanStack: seq[int32]
  callNode: seq[int32]
  callEdge: seq[int32]
  edgeCount: int32

proc loadAllInput() =
  var usedBytes = 0
  while true:
    if usedBytes == inputData.len:
      inputData.setLen(inputData.len * 2)
    let freeBytes = inputData.len - usedBytes
    let gotBytes = stdin.readBuffer(addr inputData[usedBytes], freeBytes)
    if gotBytes <= 0:
      break
    usedBytes += gotBytes
  inputData.setLen(usedBytes)
  inputBytes = usedBytes

proc nextInt(): int {.inline.} =
  while scanPos < inputBytes:
    let digitVal = int(inputData[scanPos]) - firstDigitValue
    if digitVal >= 0 and digitVal <= 9:
      break
    inc scanPos
  var parsedVal = 0
  while scanPos < inputBytes:
    let digitVal = int(inputData[scanPos]) - firstDigitValue
    if digitVal < 0 or digitVal > 9:
      break
    parsedVal = parsedVal * 10 + digitVal
    inc scanPos
  parsedVal

proc ensureCapacity(roundCount, ruleCount: int) =
  let literalCount = roundCount shl 1
  if bobChoice.len < roundCount:
    bobChoice.setLen(roundCount)
  if headEdge.len < literalCount:
    headEdge.setLen(literalCount)
    discOrder.setLen(literalCount)
    lowLink.setLen(literalCount)
    compId.setLen(literalCount)
    inStack.setLen(literalCount)
    tarjanStack.setLen(literalCount)
    callNode.setLen(literalCount)
    callEdge.setLen(literalCount)
  let neededEdges = ruleCount shl 2
  if edgeTarget.len < neededEdges:
    edgeTarget.setLen(neededEdges)
    edgeNext.setLen(neededEdges)

proc addEdge(fromLit, toLit: int32) {.inline.} =
  edgeTarget[edgeCount] = toLit
  edgeNext[edgeCount] = headEdge[fromLit]
  headEdge[fromLit] = edgeCount
  inc edgeCount

proc hasValidAssignment(literalCount: int): bool =
  var nextOrder = 0'i32
  var nextComp = 0'i32
  var stackTop = 0
  for startLit in 0 ..< literalCount:
    if discOrder[startLit] != 0'i32:
      continue
    var callTop = 0
    callNode[0] = int32(startLit)
    callEdge[0] = headEdge[startLit]
    inc nextOrder
    discOrder[startLit] = nextOrder
    lowLink[startLit] = nextOrder
    tarjanStack[stackTop] = int32(startLit)
    inc stackTop
    inStack[startLit] = true
    while callTop >= 0:
      let currLit = callNode[callTop]
      let currEdge = callEdge[callTop]
      if currEdge != -1'i32:
        callEdge[callTop] = edgeNext[currEdge]
        let targetLit = edgeTarget[currEdge]
        if discOrder[targetLit] == 0'i32:
          inc nextOrder
          discOrder[targetLit] = nextOrder
          lowLink[targetLit] = nextOrder
          tarjanStack[stackTop] = targetLit
          inc stackTop
          inStack[targetLit] = true
          inc callTop
          callNode[callTop] = targetLit
          callEdge[callTop] = headEdge[targetLit]
        elif inStack[targetLit]:
          if discOrder[targetLit] < lowLink[currLit]:
            lowLink[currLit] = discOrder[targetLit]
      else:
        if lowLink[currLit] == discOrder[currLit]:
          inc nextComp
          while true:
            dec stackTop
            let memberLit = tarjanStack[stackTop]
            inStack[memberLit] = false
            compId[memberLit] = nextComp
            if compId[memberLit xor 1'i32] == nextComp:
              return false
            if memberLit == currLit:
              break
        dec callTop
        if callTop >= 0:
          let parentLit = callNode[callTop]
          if lowLink[currLit] < lowLink[parentLit]:
            lowLink[parentLit] = lowLink[currLit]
  true

proc appendCaseAnswer(caseIndex: int; possible: bool) {.inline.} =
  outputBuffer.add("Case #")
  outputBuffer.add($caseIndex)
  if possible:
    outputBuffer.add(": yes\n")
  else:
    outputBuffer.add(": no\n")
  if outputBuffer.len >= flushBlockBytes:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

proc main() =
  loadAllInput()
  if inputBytes == 0:
    return
  ensureCapacity(initialRoundCap, initialRuleCap)
  let caseCount = nextInt()
  for caseIndex in 1 .. caseCount:
    let roundCount = nextInt()
    let ruleCount = nextInt()
    ensureCapacity(roundCount, ruleCount)
    let literalCount = roundCount shl 1
    for litIdx in 0 ..< literalCount:
      headEdge[litIdx] = -1'i32
      discOrder[litIdx] = 0'i32
      compId[litIdx] = 0'i32
      inStack[litIdx] = false
    edgeCount = 0'i32
    for roundIdx in 0 ..< roundCount:
      bobChoice[roundIdx] = int8(nextInt())
    var possible = true
    for ruleIdx in 0 ..< ruleCount:
      let roundA = nextInt() - 1
      let roundB = nextInt() - 1
      let ruleKind = nextInt()
      if possible:
        let bobA = int(bobChoice[roundA])
        let bobB = int(bobChoice[roundB])
        let litA = int32(roundA shl 1)
        let litB = int32(roundB shl 1)
        if ruleKind == 0:
          if bobA == bobB:
            if roundA != roundB:
              addEdge(litA, litB)
              addEdge(litB, litA)
              addEdge(litA + 1'i32, litB + 1'i32)
              addEdge(litB + 1'i32, litA + 1'i32)
          elif nextItemTable[bobA] == bobB:
            addEdge(litA, litA + 1'i32)
            addEdge(litB + 1'i32, litB)
          else:
            addEdge(litA + 1'i32, litA)
            addEdge(litB, litB + 1'i32)
        else:
          if bobA == bobB:
            if roundA == roundB:
              possible = false
            else:
              addEdge(litA, litB + 1'i32)
              addEdge(litB, litA + 1'i32)
              addEdge(litA + 1'i32, litB)
              addEdge(litB + 1'i32, litA)
          elif nextItemTable[bobA] == bobB:
            addEdge(litA + 1'i32, litB + 1'i32)
            addEdge(litB, litA)
          else:
            addEdge(litA, litB)
            addEdge(litB + 1'i32, litA + 1'i32)
    if possible:
      possible = hasValidAssignment(literalCount)
    appendCaseAnswer(caseIndex, possible)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

main()
