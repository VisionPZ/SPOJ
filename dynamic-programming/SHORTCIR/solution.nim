{.push checks: off.}
{.passC: "-O3".}

import algorithm, math

proc parseDoubleC(text: cstring, endPtr: ptr cstring): cdouble {.importc: "strtod", header: "<stdlib.h>".}
proc formatDoubleC(buf: cstring, size: culong, fmt: cstring): cint {.importc: "snprintf", header: "<stdio.h>", varargs.}

const
  readChunkBytes = 1 shl 16
  flushBlockBytes = 1 shl 18
  hashTableMask = 4095
  hashTableSize = 4096
  kindVar = 0'i8
  kindAnd = 1'i8
  kindOr = 2'i8
  kindNot = 3'i8
  tokVar = 0'i8
  tokAnd = 1'i8
  tokOr = 2'i8
  tokNot = 3'i8
  tokLParen = 4'i8

type
  ChildStat = object
    cost: float64
    scProb: float64
    contProb: float64
    logSc: float64
    logCont: float64
    ratioKey: float64

  FlattenTask = object
    rawIdx: int32
    parentFlat: int32
    negated: bool

proc compareChildStat(leftItem, rightItem: ChildStat): int =
  if leftItem.ratioKey < rightItem.ratioKey:
    return -1
  if leftItem.ratioKey > rightItem.ratioKey:
    return 1
  return 0

proc precedence(tokenKind: int8): int =
  if tokenKind == tokNot:
    return 3
  if tokenKind == tokAnd:
    return 2
  if tokenKind == tokOr:
    return 1
  return 0

proc wordEquals(inputData: string, wordStart, wordLen: int, literal: string): bool =
  if wordLen != literal.len:
    return false
  for i in 0 ..< wordLen:
    if inputData[wordStart + i] != literal[i]:
      return false
  return true

proc hashWord(inputData: string, wordStart, wordLen: int): uint32 =
  var h = 2166136261'u32
  for i in 0 ..< wordLen:
    h = h xor uint32(ord(inputData[wordStart + i]))
    h = h * 16777619'u32
  h = h xor (h shr 16)
  h = h * 2246822507'u32
  h = h xor (h shr 13)
  h = h * 3266489909'u32
  h = h xor (h shr 16)
  return h

proc wordsMatch(inputData: string, startA, lenA, startB, lenB: int): bool =
  if lenA != lenB:
    return false
  for i in 0 ..< lenA:
    if inputData[startA + i] != inputData[startB + i]:
      return false
  return true

proc main() =
  var inputData = newString(readChunkBytes)
  var inputLength = 0
  while true:
    if inputLength + readChunkBytes > inputData.len:
      inputData.setLen(inputData.len * 2)
    let bytesRead = stdin.readBuffer(addr inputData[inputLength], readChunkBytes)
    if bytesRead <= 0:
      break
    inputLength += bytesRead
  inputData.setLen(inputLength + 1)
  inputData[inputLength] = '\0'

  var scanPos = 0
  template skipWhitespace() =
    while scanPos < inputLength and inputData[scanPos] <= ' ':
      inc scanPos

  template skipInlineSpaces() =
    while scanPos < inputLength and (inputData[scanPos] == ' ' or inputData[scanPos] == '\t'):
      inc scanPos

  skipWhitespace()
  if scanPos >= inputLength:
    return

  var caseCount = 0
  while scanPos < inputLength and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    caseCount = caseCount * 10 + (int(inputData[scanPos]) - 48)
    inc scanPos

  var outputBuffer = newString(flushBlockBytes)
  var outputLength = 0
  var formatBuffer: array[64, char]

  var tableSlotToVar = newSeq[int32](hashTableSize)
  for slot in 0 ..< hashTableSize:
    tableSlotToVar[slot] = -1
  var usedSlots = newSeq[int32](0)
  var varStart = newSeq[int32](0)
  var varLen = newSeq[int32](0)
  var varProb = newSeq[float64](0)
  var varNeg = newSeq[bool](0)

  var opStack = newSeq[int8](0)
  var rpnKind = newSeq[int8](0)
  var rpnVar = newSeq[int32](0)

  var rawKind = newSeq[int8](0)
  var rawLeft = newSeq[int32](0)
  var rawRight = newSeq[int32](0)
  var rawVar = newSeq[int32](0)
  var nodeStack = newSeq[int32](0)

  var flatKind = newSeq[int8](0)
  var headEdge = newSeq[int32](0)
  var edgeNext = newSeq[int32](0)
  var edgeIsLeaf = newSeq[bool](0)
  var edgeRef = newSeq[int32](0)
  var taskStack = newSeq[FlattenTask](0)

  var nodeCost = newSeq[float64](0)
  var nodeTrue = newSeq[float64](0)
  var nodeFalse = newSeq[float64](0)
  var nodeLogTrue = newSeq[float64](0)
  var nodeLogFalse = newSeq[float64](0)
  var childItems = newSeq[ChildStat](0)

  proc getOrAddVar(wordStart, wordLen: int): int32 =
    let h = hashWord(inputData, wordStart, wordLen)
    var slot = int(h and hashTableMask)
    while true:
      let existing = tableSlotToVar[slot]
      if existing == -1:
        let newId = int32(varStart.len)
        tableSlotToVar[slot] = newId
        usedSlots.add(int32(slot))
        varStart.add(int32(wordStart))
        varLen.add(int32(wordLen))
        varProb.add(0.5)
        varNeg.add(false)
        return newId
      if wordsMatch(inputData, int(varStart[existing]), int(varLen[existing]), wordStart, wordLen):
        return existing
      slot = (slot + 1) and hashTableMask

  proc findVar(wordStart, wordLen: int): int32 =
    let h = hashWord(inputData, wordStart, wordLen)
    var slot = int(h and hashTableMask)
    while true:
      let existing = tableSlotToVar[slot]
      if existing == -1:
        return -1
      if wordsMatch(inputData, int(varStart[existing]), int(varLen[existing]), wordStart, wordLen):
        return existing
      slot = (slot + 1) and hashTableMask

  proc appendEdge(parentFlat: int32, isLeaf: bool, targetRef: int32) =
    let edgeIdx = int32(edgeNext.len)
    edgeNext.add(headEdge[parentFlat])
    edgeIsLeaf.add(isLeaf)
    edgeRef.add(targetRef)
    headEdge[parentFlat] = edgeIdx

  proc flushOutput() =
    if outputLength > 0:
      discard stdout.writeBuffer(addr outputBuffer[0], outputLength)
      outputLength = 0

  for _ in 0 ..< caseCount:
    for slot in usedSlots:
      tableSlotToVar[slot] = -1
    usedSlots.setLen(0)
    varStart.setLen(0)
    varLen.setLen(0)
    varProb.setLen(0)
    varNeg.setLen(0)

    opStack.setLen(0)
    rpnKind.setLen(0)
    rpnVar.setLen(0)

    skipWhitespace()
    while scanPos < inputLength and inputData[scanPos] != '\n' and inputData[scanPos] != '\r':
      skipInlineSpaces()
      if scanPos >= inputLength or inputData[scanPos] == '\n' or inputData[scanPos] == '\r':
        break
      let ch = inputData[scanPos]
      if ch == '(':
        opStack.add(tokLParen)
        inc scanPos
      elif ch == ')':
        while opStack.len > 0 and opStack[opStack.len - 1] != tokLParen:
          let popped = opStack[opStack.len - 1]
          opStack.setLen(opStack.len - 1)
          rpnKind.add(popped)
          rpnVar.add(-1)
        if opStack.len > 0:
          opStack.setLen(opStack.len - 1)
        inc scanPos
      elif ch >= 'a' and ch <= 'z':
        let wordStart = scanPos
        while scanPos < inputLength and inputData[scanPos] >= 'a' and inputData[scanPos] <= 'z':
          inc scanPos
        let wordLen = scanPos - wordStart
        if wordEquals(inputData, wordStart, wordLen, "and"):
          let prec = precedence(tokAnd)
          while opStack.len > 0 and precedence(opStack[opStack.len - 1]) >= prec:
            let popped = opStack[opStack.len - 1]
            opStack.setLen(opStack.len - 1)
            rpnKind.add(popped)
            rpnVar.add(-1)
          opStack.add(tokAnd)
        elif wordEquals(inputData, wordStart, wordLen, "or"):
          let prec = precedence(tokOr)
          while opStack.len > 0 and precedence(opStack[opStack.len - 1]) >= prec:
            let popped = opStack[opStack.len - 1]
            opStack.setLen(opStack.len - 1)
            rpnKind.add(popped)
            rpnVar.add(-1)
          opStack.add(tokOr)
        elif wordEquals(inputData, wordStart, wordLen, "not"):
          opStack.add(tokNot)
        else:
          let varId = getOrAddVar(wordStart, wordLen)
          rpnKind.add(tokVar)
          rpnVar.add(varId)
      else:
        inc scanPos

    while opStack.len > 0:
      let popped = opStack[opStack.len - 1]
      opStack.setLen(opStack.len - 1)
      if popped != tokLParen:
        rpnKind.add(popped)
        rpnVar.add(-1)

    let variableCount = varStart.len
    for _ in 0 ..< variableCount:
      skipWhitespace()
      let wordStart = scanPos
      while scanPos < inputLength and inputData[scanPos] > ' ':
        inc scanPos
      let wordLen = scanPos - wordStart
      let varId = findVar(wordStart, wordLen)
      skipWhitespace()
      let probStart = scanPos
      while scanPos < inputLength and inputData[scanPos] > ' ':
        inc scanPos
      let savedByte = inputData[scanPos]
      inputData[scanPos] = '\0'
      let parsedProb = float64(parseDoubleC(cast[cstring](addr inputData[probStart]), nil))
      inputData[scanPos] = savedByte
      if varId >= 0:
        varProb[varId] = parsedProb

    rawKind.setLen(0)
    rawLeft.setLen(0)
    rawRight.setLen(0)
    rawVar.setLen(0)
    nodeStack.setLen(0)

    for i in 0 ..< rpnKind.len:
      let tk = rpnKind[i]
      if tk == tokVar:
        let idx = int32(rawKind.len)
        rawKind.add(kindVar)
        rawLeft.add(-1)
        rawRight.add(-1)
        rawVar.add(rpnVar[i])
        nodeStack.add(idx)
      elif tk == tokNot:
        let operand = nodeStack[nodeStack.len - 1]
        nodeStack.setLen(nodeStack.len - 1)
        let idx = int32(rawKind.len)
        rawKind.add(kindNot)
        rawLeft.add(operand)
        rawRight.add(-1)
        rawVar.add(-1)
        nodeStack.add(idx)
      else:
        let rightChild = nodeStack[nodeStack.len - 1]
        let leftChild = nodeStack[nodeStack.len - 2]
        nodeStack.setLen(nodeStack.len - 2)
        let idx = int32(rawKind.len)
        rawKind.add(if tk == tokAnd: kindAnd else: kindOr)
        rawLeft.add(leftChild)
        rawRight.add(rightChild)
        rawVar.add(-1)
        nodeStack.add(idx)

    var answer = 1.0
    if nodeStack.len > 0:
      let rootRaw = nodeStack[nodeStack.len - 1]
      flatKind.setLen(0)
      headEdge.setLen(0)
      edgeNext.setLen(0)
      edgeIsLeaf.setLen(0)
      edgeRef.setLen(0)
      taskStack.setLen(0)

      taskStack.add(FlattenTask(rawIdx: rootRaw, parentFlat: -1, negated: false))
      while taskStack.len > 0:
        let task = taskStack[taskStack.len - 1]
        taskStack.setLen(taskStack.len - 1)
        let rk = rawKind[task.rawIdx]
        if rk == kindNot:
          taskStack.add(FlattenTask(rawIdx: rawLeft[task.rawIdx], parentFlat: task.parentFlat, negated: not task.negated))
        elif rk == kindVar:
          let vid = rawVar[task.rawIdx]
          varNeg[vid] = task.negated
          if task.parentFlat >= 0:
            appendEdge(task.parentFlat, true, vid)
        else:
          var effKind = rk
          if task.negated:
            effKind = if rk == kindAnd: kindOr else: kindAnd
          var targetFlat = task.parentFlat
          if targetFlat < 0 or flatKind[targetFlat] != effKind:
            targetFlat = int32(flatKind.len)
            flatKind.add(effKind)
            headEdge.add(-1)
            if task.parentFlat >= 0:
              appendEdge(task.parentFlat, false, targetFlat)
          taskStack.add(FlattenTask(rawIdx: rawRight[task.rawIdx], parentFlat: targetFlat, negated: task.negated))
          taskStack.add(FlattenTask(rawIdx: rawLeft[task.rawIdx], parentFlat: targetFlat, negated: task.negated))

      let flatCount = flatKind.len
      if flatCount > 0:
        nodeCost.setLen(flatCount)
        nodeTrue.setLen(flatCount)
        nodeFalse.setLen(flatCount)
        nodeLogTrue.setLen(flatCount)
        nodeLogFalse.setLen(flatCount)

        for flatIdx in countdown(flatCount - 1, 0):
          let isAndNode = flatKind[flatIdx] == kindAnd
          childItems.setLen(0)
          var edgeIdx = headEdge[flatIdx]
          while edgeIdx >= 0:
            let refIdx = edgeRef[edgeIdx]
            if edgeIsLeaf[edgeIdx]:
              let prob = varProb[refIdx]
              let trueProb = if varNeg[refIdx]: 1.0 - prob else: prob
              let falseProb = if varNeg[refIdx]: prob else: 1.0 - prob
              let scVal = if isAndNode: falseProb else: trueProb
              let contVal = if isAndNode: trueProb else: falseProb
              let logScVal = ln(scVal)
              let logContVal = ln(contVal)
              childItems.add(ChildStat(
                cost: 1.0,
                scProb: scVal,
                contProb: contVal,
                logSc: logScVal,
                logCont: logContVal,
                ratioKey: -logScVal
              ))
            else:
              let costVal = nodeCost[refIdx]
              let scVal = if isAndNode: nodeFalse[refIdx] else: nodeTrue[refIdx]
              let contVal = if isAndNode: nodeTrue[refIdx] else: nodeFalse[refIdx]
              let logScVal = if isAndNode: nodeLogFalse[refIdx] else: nodeLogTrue[refIdx]
              let logContVal = if isAndNode: nodeLogTrue[refIdx] else: nodeLogFalse[refIdx]
              childItems.add(ChildStat(
                cost: costVal,
                scProb: scVal,
                contProb: contVal,
                logSc: logScVal,
                logCont: logContVal,
                ratioKey: ln(costVal) - logScVal
              ))
            edgeIdx = edgeNext[edgeIdx]

          childItems.sort(compareChildStat)

          var expectedCost = 0.0
          var reachProb = 1.0
          var scProbSum = 0.0
          var logContSum = 0.0
          for i in 0 ..< childItems.len:
            let item = childItems[i]
            expectedCost += reachProb * item.cost
            scProbSum += reachProb * item.scProb
            reachProb *= item.contProb
            logContSum += item.logCont

          var logScTotal: float64
          if scProbSum > 0.0:
            logScTotal = ln(scProbSum)
          else:
            var bestLogTerm = -1.0e308
            var prefixLog = 0.0
            for i in 0 ..< childItems.len:
              let item = childItems[i]
              let termLog = prefixLog + item.logSc
              if termLog > bestLogTerm:
                bestLogTerm = termLog
              prefixLog += item.logCont
            var expSum = 0.0
            prefixLog = 0.0
            for i in 0 ..< childItems.len:
              let item = childItems[i]
              expSum += exp(prefixLog + item.logSc - bestLogTerm)
              prefixLog += item.logCont
            logScTotal = bestLogTerm + ln(expSum)

          nodeCost[flatIdx] = expectedCost
          if isAndNode:
            nodeTrue[flatIdx] = reachProb
            nodeFalse[flatIdx] = scProbSum
            nodeLogTrue[flatIdx] = logContSum
            nodeLogFalse[flatIdx] = logScTotal
          else:
            nodeTrue[flatIdx] = scProbSum
            nodeFalse[flatIdx] = reachProb
            nodeLogTrue[flatIdx] = logScTotal
            nodeLogFalse[flatIdx] = logContSum

        answer = nodeCost[0]

    if outputLength + 64 > flushBlockBytes:
      flushOutput()
    let written = int(formatDoubleC(cast[cstring](addr formatBuffer[0]), culong(64), "%.6f", answer))
    for i in 0 ..< written:
      outputBuffer[outputLength] = formatBuffer[i]
      inc outputLength
    outputBuffer[outputLength] = '\n'
    inc outputLength

  flushOutput()

main()
{.pop.}
