{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 18
const readChunkBytes = 1 shl 18
const alphaSize = 26
const asciiZero = 48
const asciiLowerA = 97
const asciiLowerZ = 122
const modOne = 1000000007'u32
const modTwo = 1000000009'u32
const baseOne = 233333333'u32
const baseTwo = 911382323'u32
const maxTrieLog = 16
const maxSamLog = 17

type AlphaRow = array[alphaSize, int32]

var
  trieCount: int32
  maxDepth: int32
  triePar: seq[int32]
  trieChar: seq[int32]
  trieDepth: seq[int32]
  trieChild: seq[AlphaRow]
  trieFirstChild: seq[int32]
  trieNextSibling: seq[int32]
  trieBfsOrder: seq[int32]
  trieUp: array[maxTrieLog + 1, seq[int32]]
  trieSubHeight: seq[int32]
  trieHeavy: seq[int32]
  ladderNodes: seq[int32]
  ladderPos: seq[int32]
  logTwoTable: seq[int32]
  powOne: seq[uint32]
  powTwo: seq[uint32]
  trieRevHashOne: seq[uint32]
  trieRevHashTwo: seq[uint32]
  trieSamPos: seq[int32]
  trieRank: seq[int32]

  samCount: int32
  samLen: seq[int32]
  samLink: seq[int32]
  samTrans: seq[AlphaRow]
  linkChild: seq[AlphaRow]
  samRep: seq[int32]
  samTrieNode: seq[int32]
  samTin: seq[int32]
  samTout: seq[int32]
  samUp: array[maxSamLog + 1, seq[int32]]
  saRev: seq[int32]
  saCount: int32

  ropeCount: int32
  ropeLeft: seq[int32]
  ropeRight: seq[int32]
  ropeSize: seq[int32]
  ropeHashOne: seq[uint32]
  ropeHashTwo: seq[uint32]
  ropeHeight: seq[uint8]
  ropeChar: seq[uint8]

  bitTree: seq[int32]

proc addModOne(firstVal, secondVal: uint32): uint32 {.inline.} =
  let sumVal = firstVal + secondVal
  if sumVal >= modOne: sumVal - modOne else: sumVal

proc subModOne(firstVal, secondVal: uint32): uint32 {.inline.} =
  if firstVal >= secondVal: firstVal - secondVal else: firstVal + modOne - secondVal

proc mulModOne(firstVal, secondVal: uint32): uint32 {.inline.} =
  uint32((uint64(firstVal) * uint64(secondVal)) mod uint64(modOne))

proc addModTwo(firstVal, secondVal: uint32): uint32 {.inline.} =
  let sumVal = firstVal + secondVal
  if sumVal >= modTwo: sumVal - modTwo else: sumVal

proc subModTwo(firstVal, secondVal: uint32): uint32 {.inline.} =
  if firstVal >= secondVal: firstVal - secondVal else: firstVal + modTwo - secondVal

proc mulModTwo(firstVal, secondVal: uint32): uint32 {.inline.} =
  uint32((uint64(firstVal) * uint64(secondVal)) mod uint64(modTwo))

proc readAllInput(): string =
  var buffer = newString(readChunkBytes)
  var totalLen = 0
  while true:
    if totalLen + readChunkBytes > buffer.len:
      buffer.setLen(buffer.len * 2)
    let got = readBuffer(stdin, addr buffer[totalLen], readChunkBytes)
    if got <= 0:
      break
    totalLen += got
  buffer.setLen(totalLen)
  buffer

proc nextInt(inputData: string, scanPos: var int): int32 =
  let totalLen = inputData.len
  while scanPos < totalLen:
    let byteVal = ord(inputData[scanPos])
    if byteVal >= asciiZero and byteVal <= asciiZero + 9:
      break
    inc scanPos
  var value: int32 = 0
  while scanPos < totalLen:
    let digit = ord(inputData[scanPos]) - asciiZero
    if digit < 0 or digit > 9:
      break
    value = value * 10 + int32(digit)
    inc scanPos
  value

proc nextLower(inputData: string, scanPos: var int): int32 =
  let totalLen = inputData.len
  while scanPos < totalLen:
    let byteVal = ord(inputData[scanPos])
    if byteVal >= asciiLowerA and byteVal <= asciiLowerZ:
      inc scanPos
      return int32(byteVal - asciiLowerA)
    inc scanPos
  0

proc flushOutput(outputBuffer: var string, forceFlush: bool) =
  if outputBuffer.len > 0 and (forceFlush or outputBuffer.len >= flushBlockBytes):
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

proc appendIntLine(outputBuffer: var string, value: int32) =
  var digits: array[16, char]
  var num = value
  var lenDigits = 0
  if num == 0:
    digits[0] = '0'
    lenDigits = 1
  else:
    while num > 0:
      let q = num div 10
      digits[lenDigits] = chr(asciiZero + (num - q * 10))
      num = q
      inc lenDigits
  for idx in countdown(lenDigits - 1, 0):
    outputBuffer.add(digits[idx])
  outputBuffer.add('\n')
  if outputBuffer.len >= flushBlockBytes:
    flushOutput(outputBuffer, false)

proc ensureRopeCap(needed: int32) {.inline.} =
  if needed >= int32(ropeLeft.len):
    var newCap = ropeLeft.len * 2
    if newCap < 1024:
      newCap = 1024
    while int32(newCap) <= needed:
      newCap = newCap * 2
    ropeLeft.setLen(newCap)
    ropeRight.setLen(newCap)
    ropeSize.setLen(newCap)
    ropeHashOne.setLen(newCap)
    ropeHashTwo.setLen(newCap)
    ropeHeight.setLen(newCap)
    ropeChar.setLen(newCap)

proc avlLeaf(ch: int32): int32 {.inline.} =
  inc ropeCount
  let id = ropeCount
  ensureRopeCap(id)
  ropeLeft[id] = 0
  ropeRight[id] = 0
  ropeSize[id] = 1
  ropeHeight[id] = 0
  ropeChar[id] = uint8(ch)
  let hVal = uint32(ch + 1)
  ropeHashOne[id] = hVal
  ropeHashTwo[id] = hVal
  id

proc avlMake(leftId, rightId: int32): int32 {.inline.} =
  inc ropeCount
  let id = ropeCount
  ensureRopeCap(id)
  let leftSz = ropeSize[leftId]
  let rightSz = ropeSize[rightId]
  ropeLeft[id] = leftId
  ropeRight[id] = rightId
  ropeSize[id] = leftSz + rightSz
  let leftHt = ropeHeight[leftId]
  let rightHt = ropeHeight[rightId]
  ropeHeight[id] = (if leftHt >= rightHt: leftHt else: rightHt) + 1
  ropeHashOne[id] = addModOne(mulModOne(ropeHashOne[leftId], powOne[rightSz]), ropeHashOne[rightId])
  ropeHashTwo[id] = addModTwo(mulModTwo(ropeHashTwo[leftId], powTwo[rightSz]), ropeHashTwo[rightId])
  id

proc avlJoin(leftId, rightId: int32): int32 =
  if leftId == 0:
    return rightId
  if rightId == 0:
    return leftId
  let leftHt = int(ropeHeight[leftId])
  let rightHt = int(ropeHeight[rightId])
  if leftHt > rightHt + 1:
    let newRight = avlJoin(ropeRight[leftId], rightId)
    let leftChild = ropeLeft[leftId]
    if int(ropeHeight[newRight]) <= int(ropeHeight[leftChild]) + 1:
      return avlMake(leftChild, newRight)
    let nrLeft = ropeLeft[newRight]
    let nrRight = ropeRight[newRight]
    if ropeHeight[nrRight] >= ropeHeight[nrLeft]:
      return avlMake(avlMake(leftChild, nrLeft), nrRight)
    let pivotLeft = avlMake(leftChild, ropeLeft[nrLeft])
    let pivotRight = avlMake(ropeRight[nrLeft], nrRight)
    return avlMake(pivotLeft, pivotRight)
  elif rightHt > leftHt + 1:
    let newLeft = avlJoin(leftId, ropeLeft[rightId])
    let rightChild = ropeRight[rightId]
    if int(ropeHeight[newLeft]) <= int(ropeHeight[rightChild]) + 1:
      return avlMake(newLeft, rightChild)
    let nlLeft = ropeLeft[newLeft]
    let nlRight = ropeRight[newLeft]
    if ropeHeight[nlLeft] >= ropeHeight[nlRight]:
      return avlMake(nlLeft, avlMake(nlRight, rightChild))
    let pivotLeft = avlMake(nlLeft, ropeLeft[nlRight])
    let pivotRight = avlMake(ropeRight[nlRight], rightChild)
    return avlMake(pivotLeft, pivotRight)
  else:
    return avlMake(leftId, rightId)

proc levelAnc(nodeId, dist: int32): int32 {.inline.} =
  if dist == 0:
    return nodeId
  let bitIdx = int(logTwoTable[dist])
  let midNode = trieUp[bitIdx][nodeId]
  let remDist = dist - int32(1 shl bitIdx)
  ladderNodes[ladderPos[midNode] - remDist]

proc compareRope(ropeId, nodeLen: int32, pos: var int32, curNode: var int32): int32 =
  if pos >= nodeLen:
    return 1
  let segLen = ropeSize[ropeId]
  let leftChild = ropeLeft[ropeId]
  if leftChild == 0:
    let pChar = int32(ropeChar[ropeId])
    let uChar = trieChar[curNode]
    if pChar < uChar:
      return -1
    if pChar > uChar:
      return 1
    inc pos
    curNode = triePar[curNode]
    return -2
  if pos + segLen <= nodeLen:
    let topNode = levelAnc(curNode, segLen)
    let topDepth = trieDepth[topNode]
    let diffOne = subModOne(trieRevHashOne[curNode], trieRevHashOne[topNode])
    let expectOne = mulModOne(ropeHashOne[ropeId], powOne[topDepth])
    if diffOne == expectOne:
      let diffTwo = subModTwo(trieRevHashTwo[curNode], trieRevHashTwo[topNode])
      let expectTwo = mulModTwo(ropeHashTwo[ropeId], powTwo[topDepth])
      if diffTwo == expectTwo:
        pos += segLen
        curNode = topNode
        return -2
  let leftRes = compareRope(leftChild, nodeLen, pos, curNode)
  if leftRes != -2:
    return leftRes
  compareRope(ropeRight[ropeId], nodeLen, pos, curNode)

proc samNewState(lengthVal: int32): int32 {.inline.} =
  inc samCount
  let id = samCount
  samLen[id] = lengthVal
  samLink[id] = 0
  samRep[id] = 0
  samTrieNode[id] = 0
  id

proc samExtend(lastState, ch: int32): int32 =
  let existing = samTrans[lastState][ch]
  if existing != 0:
    if samLen[existing] == samLen[lastState] + 1:
      return existing
    let cloneId = samNewState(samLen[lastState] + 1)
    samTrans[cloneId] = samTrans[existing]
    samLink[cloneId] = samLink[existing]
    var walk = lastState
    while walk != 0 and samTrans[walk][ch] == existing:
      samTrans[walk][ch] = cloneId
      walk = samLink[walk]
    samLink[existing] = cloneId
    return cloneId
  let curId = samNewState(samLen[lastState] + 1)
  var walk = lastState
  while walk != 0 and samTrans[walk][ch] == 0:
    samTrans[walk][ch] = curId
    walk = samLink[walk]
  if walk == 0:
    samLink[curId] = 1
  else:
    let nextState = samTrans[walk][ch]
    if samLen[nextState] == samLen[walk] + 1:
      samLink[curId] = nextState
    else:
      let cloneId = samNewState(samLen[walk] + 1)
      samTrans[cloneId] = samTrans[nextState]
      samLink[cloneId] = samLink[nextState]
      while walk != 0 and samTrans[walk][ch] == nextState:
        samTrans[walk][ch] = cloneId
        walk = samLink[walk]
      samLink[nextState] = cloneId
      samLink[curId] = cloneId
  curId

proc bitAdd(index, delta: int32) {.inline.} =
  var pos = index
  while pos <= saCount:
    bitTree[pos] += delta
    pos += pos and (-pos)

proc bitSum(index: int32): int32 {.inline.} =
  var pos = index
  var total: int32 = 0
  while pos > 0:
    total += bitTree[pos]
    pos -= pos and (-pos)
  total

proc preprocessTrie() =
  let nodesTotal = int(trieCount) + 1
  trieFirstChild = newSeq[int32](nodesTotal)
  trieNextSibling = newSeq[int32](nodesTotal)
  for nodeId in 2'i32 .. trieCount:
    let parentId = triePar[nodeId]
    trieNextSibling[nodeId] = trieFirstChild[parentId]
    trieFirstChild[parentId] = nodeId
  trieBfsOrder = newSeq[int32](int(trieCount))
  var headIdx = 0
  var tailIdx = 0
  trieBfsOrder[tailIdx] = 1
  inc tailIdx
  while headIdx < tailIdx:
    let curId = trieBfsOrder[headIdx]
    inc headIdx
    var childId = trieFirstChild[curId]
    while childId != 0:
      trieBfsOrder[tailIdx] = childId
      inc tailIdx
      childId = trieNextSibling[childId]
  let powLen = int(maxDepth) + 2
  powOne = newSeq[uint32](powLen)
  powTwo = newSeq[uint32](powLen)
  powOne[0] = 1'u32
  powTwo[0] = 1'u32
  for idx in 1 ..< powLen:
    powOne[idx] = mulModOne(powOne[idx - 1], baseOne)
    powTwo[idx] = mulModTwo(powTwo[idx - 1], baseTwo)
  logTwoTable = newSeq[int32](powLen)
  for idx in 2 ..< powLen:
    logTwoTable[idx] = logTwoTable[idx shr 1] + 1
  trieRevHashOne = newSeq[uint32](nodesTotal)
  trieRevHashTwo = newSeq[uint32](nodesTotal)
  for level in 0 .. maxTrieLog:
    trieUp[level] = newSeq[int32](nodesTotal)
  for orderIdx in 1 ..< int(trieCount):
    let nodeId = trieBfsOrder[orderIdx]
    let parentId = triePar[nodeId]
    let depthIdx = int(trieDepth[nodeId]) - 1
    let charVal = uint32(trieChar[nodeId] + 1)
    trieRevHashOne[nodeId] = addModOne(trieRevHashOne[parentId], mulModOne(charVal, powOne[depthIdx]))
    trieRevHashTwo[nodeId] = addModTwo(trieRevHashTwo[parentId], mulModTwo(charVal, powTwo[depthIdx]))
    trieUp[0][nodeId] = parentId
    for level in 1 .. maxTrieLog:
      let midNode = trieUp[level - 1][nodeId]
      if midNode != 0:
        trieUp[level][nodeId] = trieUp[level - 1][midNode]
  trieSubHeight = newSeq[int32](nodesTotal)
  trieHeavy = newSeq[int32](nodesTotal)
  for orderIdx in countdown(int(trieCount) - 1, 0):
    let nodeId = trieBfsOrder[orderIdx]
    var bestHeight: int32 = -1
    var bestChild: int32 = 0
    var childId = trieFirstChild[nodeId]
    while childId != 0:
      if trieSubHeight[childId] > bestHeight:
        bestHeight = trieSubHeight[childId]
        bestChild = childId
      childId = trieNextSibling[childId]
    trieSubHeight[nodeId] = bestHeight + 1
    trieHeavy[nodeId] = bestChild
  ladderNodes = newSeqOfCap[int32](nodesTotal * 2)
  ladderPos = newSeq[int32](nodesTotal)
  var ancBuf = newSeqOfCap[int32](int(maxDepth) + 2)
  for orderIdx in 0 ..< int(trieCount):
    let headNode = trieBfsOrder[orderIdx]
    let parentId = triePar[headNode]
    if parentId != 0 and trieHeavy[parentId] == headNode:
      continue
    var pathLen: int32 = 0
    var walk = headNode
    while walk != 0:
      inc pathLen
      walk = trieHeavy[walk]
    ancBuf.setLen(0)
    var upWalk = parentId
    var taken: int32 = 0
    while upWalk != 0 and taken < pathLen:
      ancBuf.add(upWalk)
      inc taken
      upWalk = triePar[upWalk]
    for revIdx in countdown(ancBuf.len - 1, 0):
      ladderNodes.add(ancBuf[revIdx])
    walk = headNode
    while walk != 0:
      ladderPos[walk] = int32(ladderNodes.len)
      ladderNodes.add(walk)
      walk = trieHeavy[walk]

proc buildGeneralizedSam() =
  let maxStates = int(trieCount) * 2 + 2
  trieSamPos = newSeq[int32](int(trieCount) + 1)
  samLen = newSeq[int32](maxStates)
  samLink = newSeq[int32](maxStates)
  samTrans = newSeq[AlphaRow](maxStates)
  linkChild = newSeq[AlphaRow](maxStates)
  samRep = newSeq[int32](maxStates)
  samTrieNode = newSeq[int32](maxStates)
  samCount = 1
  samLen[1] = 0
  samLink[1] = 0
  trieSamPos[1] = 1
  for orderIdx in 1 ..< int(trieCount):
    let nodeId = trieBfsOrder[orderIdx]
    let lastState = trieSamPos[triePar[nodeId]]
    let newState = samExtend(lastState, trieChar[nodeId])
    trieSamPos[nodeId] = newState
    samTrieNode[newState] = nodeId
    samRep[newState] = nodeId
  let statesTotal = int(samCount) + 1
  var lenBucket = newSeq[int32](int(maxDepth) + 2)
  for stateId in 1'i32 .. samCount:
    inc lenBucket[samLen[stateId]]
  for lenVal in 1 .. int(maxDepth):
    lenBucket[lenVal] += lenBucket[lenVal - 1]
  var lenOrder = newSeq[int32](int(samCount))
  for stateId in countdown(samCount, 1'i32):
    let lv = int(samLen[stateId])
    dec lenBucket[lv]
    lenOrder[lenBucket[lv]] = stateId
  for idx in countdown(int(samCount) - 1, 1):
    let stateId = lenOrder[idx]
    let parentState = samLink[stateId]
    if samRep[parentState] == 0:
      samRep[parentState] = samRep[stateId]
  for stateId in 2'i32 .. samCount:
    let parentState = samLink[stateId]
    let prepChar = trieChar[levelAnc(samRep[stateId], samLen[parentState])]
    linkChild[parentState][prepChar] = stateId
  for level in 0 .. maxSamLog:
    samUp[level] = newSeq[int32](statesTotal)
  for idx in 1 ..< int(samCount):
    let stateId = lenOrder[idx]
    let parentState = samLink[stateId]
    samUp[0][stateId] = parentState
    for level in 1 .. maxSamLog:
      let midState = samUp[level - 1][stateId]
      if midState != 0:
        samUp[level][stateId] = samUp[level - 1][midState]
  samTin = newSeq[int32](statesTotal)
  samTout = newSeq[int32](statesTotal)
  saRev = newSeq[int32](int(trieCount) + 1)
  trieRank = newSeq[int32](int(trieCount) + 1)
  saCount = 0
  var dfsStack = newSeqOfCap[int32](statesTotal * 2)
  dfsStack.add(1)
  while dfsStack.len > 0:
    let item = dfsStack.pop()
    if item > 0:
      samTin[item] = saCount + 1
      let mappedNode = samTrieNode[item]
      if mappedNode != 0:
        inc saCount
        saRev[saCount] = mappedNode
        trieRank[mappedNode] = saCount
      dfsStack.add(-item)
      for ch in countdown(alphaSize - 1, 0):
        let childState = linkChild[item][ch]
        if childState != 0:
          dfsStack.add(childState)
    else:
      samTout[-item] = saCount

proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  let opCount = nextInt(inputData, scanPos)
  let maxSIds = int(opCount) + 2
  let maxTIds = int(opCount) + 2
  trieCount = 1
  maxDepth = 0
  triePar = newSeqOfCap[int32](min(maxSIds, 100005))
  trieChar = newSeqOfCap[int32](min(maxSIds, 100005))
  trieDepth = newSeqOfCap[int32](min(maxSIds, 100005))
  trieChild = newSeqOfCap[AlphaRow](min(maxSIds, 100005))
  var emptyRow: AlphaRow
  triePar.add(0)
  trieChar.add(0)
  trieDepth.add(0)
  trieChild.add(emptyRow)
  triePar.add(0)
  trieChar.add(0)
  trieDepth.add(0)
  trieChild.add(emptyRow)
  var sIdToNode = newSeqOfCap[int32](min(maxSIds, 100005))
  sIdToNode.add(0)
  sIdToNode.add(1)
  var tOpKind = newSeqOfCap[uint8](maxTIds)
  var tSide = newSeqOfCap[uint8](maxTIds)
  var tChar = newSeqOfCap[uint8](maxTIds)
  var tParentA = newSeqOfCap[int32](maxTIds)
  var tParentB = newSeqOfCap[int32](maxTIds)
  tOpKind.add(0); tOpKind.add(0)
  tSide.add(0); tSide.add(0)
  tChar.add(0); tChar.add(0)
  tParentA.add(0); tParentA.add(0)
  tParentB.add(0); tParentB.add(0)
  var needRope = newSeq[bool](maxTIds)
  var queryTi = newSeqOfCap[int32](min(maxSIds, 100005))
  var querySi = newSeqOfCap[int32](min(maxSIds, 100005))
  var tCount: int32 = 1
  for opIdx in 0 ..< int(opCount):
    let kind = nextInt(inputData, scanPos)
    if kind == 1:
      let sId = nextInt(inputData, scanPos)
      let ch = nextLower(inputData, scanPos)
      let parentNode = sIdToNode[sId]
      var childNode = trieChild[parentNode][ch]
      if childNode == 0:
        inc trieCount
        childNode = trieCount
        triePar.add(parentNode)
        trieChar.add(ch)
        let newDepth = trieDepth[parentNode] + 1
        trieDepth.add(newDepth)
        if newDepth > maxDepth:
          maxDepth = newDepth
        trieChild.add(emptyRow)
        trieChild[parentNode][ch] = childNode
      sIdToNode.add(childNode)
    elif kind == 2:
      let side = nextInt(inputData, scanPos)
      let tId = nextInt(inputData, scanPos)
      let ch = nextLower(inputData, scanPos)
      inc tCount
      tOpKind.add(2'u8)
      tSide.add(uint8(side))
      tChar.add(uint8(ch))
      tParentA.add(tId)
      tParentB.add(0)
    elif kind == 3:
      let leftId = nextInt(inputData, scanPos)
      let rightId = nextInt(inputData, scanPos)
      inc tCount
      tOpKind.add(3'u8)
      tSide.add(0'u8)
      tChar.add(0'u8)
      tParentA.add(leftId)
      tParentB.add(rightId)
      needRope[leftId] = true
      needRope[rightId] = true
    elif kind == 4:
      let tId = nextInt(inputData, scanPos)
      let sId = nextInt(inputData, scanPos)
      queryTi.add(tId)
      querySi.add(sIdToNode[sId])
  trieChild = @[]
  sIdToNode = @[]
  for tId in countdown(tCount, 2'i32):
    if needRope[tId]:
      let parentA = tParentA[tId]
      if parentA > 1:
        needRope[parentA] = true
      let parentB = tParentB[tId]
      if parentB > 1:
        needRope[parentB] = true
  preprocessTrie()
  buildGeneralizedSam()
  let tTotal = int(tCount) + 1
  var tLen = newSeq[int32](tTotal)
  var tSam = newSeq[int32](tTotal)
  var tRope = newSeq[int32](tTotal)
  tLen[1] = 0
  tSam[1] = 1
  tRope[1] = 0
  ropeCount = 0
  ropeLeft = newSeq[int32](1024)
  ropeRight = newSeq[int32](1024)
  ropeSize = newSeq[int32](1024)
  ropeHashOne = newSeq[uint32](1024)
  ropeHashTwo = newSeq[uint32](1024)
  ropeHeight = newSeq[uint8](1024)
  ropeChar = newSeq[uint8](1024)
  for tId in 2'i32 .. tCount:
    if tOpKind[tId] == 2'u8:
      let srcId = tParentA[tId]
      let srcLen = tLen[srcId]
      if srcLen < 0:
        tLen[tId] = -1
      else:
        let ch = int32(tChar[tId])
        let srcState = tSam[srcId]
        var nextState: int32 = 0
        if tSide[tId] == 1'u8:
          nextState = samTrans[srcState][ch]
        else:
          if srcLen < samLen[srcState]:
            if trieChar[levelAnc(samRep[srcState], srcLen)] == ch:
              nextState = srcState
          else:
            nextState = linkChild[srcState][ch]
        if nextState == 0:
          tLen[tId] = -1
        else:
          tLen[tId] = srcLen + 1
          tSam[tId] = nextState
          if needRope[tId]:
            let leafNode = avlLeaf(ch)
            if tSide[tId] == 0'u8:
              tRope[tId] = avlJoin(tRope[srcId], leafNode)
            else:
              tRope[tId] = avlJoin(leafNode, tRope[srcId])
    else:
      let leftId = tParentA[tId]
      let rightId = tParentB[tId]
      let lenLeft = tLen[leftId]
      let lenRight = tLen[rightId]
      if lenLeft < 0 or lenRight < 0 or lenLeft + lenRight > maxDepth:
        tLen[tId] = -1
      elif lenLeft == 0:
        tLen[tId] = lenRight
        tSam[tId] = tSam[rightId]
        tRope[tId] = tRope[rightId]
      elif lenRight == 0:
        tLen[tId] = lenLeft
        tSam[tId] = tSam[leftId]
        tRope[tId] = tRope[leftId]
      else:
        let savedRopeCount = ropeCount
        let mergedRope = avlJoin(tRope[rightId], tRope[leftId])
        let totalLen = lenLeft + lenRight
        var lowIdx: int32 = 1
        var highIdx = saCount
        var foundNode: int32 = 0
        while lowIdx <= highIdx:
          let midIdx = (lowIdx + highIdx) shr 1
          let candNode = saRev[midIdx]
          var matchPos: int32 = 0
          var walkNode = candNode
          let cmpRes = compareRope(mergedRope, trieDepth[candNode], matchPos, walkNode)
          if cmpRes == -2:
            foundNode = candNode
            break
          elif cmpRes < 0:
            highIdx = midIdx - 1
          else:
            lowIdx = midIdx + 1
        if foundNode == 0:
          tLen[tId] = -1
          ropeCount = savedRopeCount
        else:
          var stateId = trieSamPos[foundNode]
          for level in countdown(maxSamLog, 0):
            let ancState = samUp[level][stateId]
            if ancState != 0 and samLen[ancState] >= totalLen:
              stateId = ancState
          tLen[tId] = totalLen
          tSam[tId] = stateId
          if needRope[tId]:
            tRope[tId] = mergedRope
          else:
            ropeCount = savedRopeCount
  let queryCount = queryTi.len
  var answers = newSeq[int32](queryCount)
  var queryHead = newSeq[int32](int(trieCount) + 1)
  var queryNext = newSeq[int32](queryCount)
  var queryLeft = newSeq[int32](queryCount)
  var queryRight = newSeq[int32](queryCount)
  for qIdx in 0 ..< queryCount:
    let tId = queryTi[qIdx]
    if tLen[tId] <= 0:
      answers[qIdx] = 0
    else:
      let stateId = tSam[tId]
      queryLeft[qIdx] = samTin[stateId]
      queryRight[qIdx] = samTout[stateId]
      let sNode = querySi[qIdx]
      queryNext[qIdx] = queryHead[sNode]
      queryHead[sNode] = int32(qIdx) + 1
  bitTree = newSeq[int32](int(saCount) + 2)
  var walkStack = newSeqOfCap[int32](int(trieCount) * 2 + 2)
  walkStack.add(1)
  while walkStack.len > 0:
    let item = walkStack.pop()
    if item > 0:
      if item != 1:
        bitAdd(trieRank[item], 1)
      var qLink = queryHead[item]
      while qLink != 0:
        let qIdx = int(qLink) - 1
        answers[qIdx] = bitSum(queryRight[qIdx]) - bitSum(queryLeft[qIdx] - 1)
        qLink = queryNext[qIdx]
      walkStack.add(-item)
      var childNode = trieFirstChild[item]
      while childNode != 0:
        walkStack.add(childNode)
        childNode = trieNextSibling[childNode]
    else:
      let nodeId = -item
      if nodeId != 1:
        bitAdd(trieRank[nodeId], -1)
  var outputBuffer = newStringOfCap(flushBlockBytes * 2)
  for qIdx in 0 ..< queryCount:
    appendIntLine(outputBuffer, answers[qIdx])
  flushOutput(outputBuffer, true)

main()
