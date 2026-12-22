{.push checks: off.}
{.passC: "-O3".}

const
  alphabetSize = 26
  maxStates = 160005
  flushBlockBytes = 1 shl 18
  readChunkBytes = 1 shl 16
  zeroDigitCode = 48
  lowerACode = 97
  lowerZCode = 122
  rootState = 1'i32

var
  nextTransition = newSeq[int32](maxStates * alphabetSize)
  maxLength: array[maxStates, int32]
  suffixLink: array[maxStates, int32]
  leftChild: array[maxStates, int32]
  rightChild: array[maxStates, int32]
  splayParent: array[maxStates, int32]
  nodeValue: array[maxStates, int32]
  lazyAdd: array[maxStates, int32]
  splayStack: array[maxStates, int32]
  stateCount: int32 = rootState
  lastState: int32 = rootState

proc isSplayRoot(node: int32): bool {.inline.} =
  let parentNode = splayParent[node]
  parentNode == 0 or (leftChild[parentNode] != node and rightChild[parentNode] != node)

proc pushLazy(node: int32) {.inline.} =
  let delta = lazyAdd[node]
  if delta != 0:
    let leftNode = leftChild[node]
    if leftNode != 0:
      nodeValue[leftNode] += delta
      lazyAdd[leftNode] += delta
    let rightNode = rightChild[node]
    if rightNode != 0:
      nodeValue[rightNode] += delta
      lazyAdd[rightNode] += delta
    lazyAdd[node] = 0

proc rotateNode(node: int32) {.inline.} =
  let parentNode = splayParent[node]
  let grandNode = splayParent[parentNode]
  let isRightChild = rightChild[parentNode] == node
  let movedChild = (if isRightChild: leftChild[node] else: rightChild[node])
  if not isSplayRoot(parentNode):
    if leftChild[grandNode] == parentNode:
      leftChild[grandNode] = node
    else:
      rightChild[grandNode] = node
  splayParent[node] = grandNode
  if isRightChild:
    leftChild[node] = parentNode
    rightChild[parentNode] = movedChild
  else:
    rightChild[node] = parentNode
    leftChild[parentNode] = movedChild
  if movedChild != 0:
    splayParent[movedChild] = parentNode
  splayParent[parentNode] = node

proc splayTree(node: int32) =
  var stackTop = 0
  var walkNode = node
  splayStack[stackTop] = walkNode
  inc stackTop
  while not isSplayRoot(walkNode):
    walkNode = splayParent[walkNode]
    splayStack[stackTop] = walkNode
    inc stackTop
  while stackTop > 0:
    dec stackTop
    pushLazy(splayStack[stackTop])
  while not isSplayRoot(node):
    let parentNode = splayParent[node]
    if not isSplayRoot(parentNode):
      let grandNode = splayParent[parentNode]
      if (leftChild[grandNode] == parentNode) == (leftChild[parentNode] == node):
        rotateNode(parentNode)
      else:
        rotateNode(node)
    rotateNode(node)

proc accessTree(node: int32) =
  var lastBranch: int32 = 0
  var walkNode = node
  while walkNode != 0:
    splayTree(walkNode)
    rightChild[walkNode] = lastBranch
    lastBranch = walkNode
    walkNode = splayParent[walkNode]
  splayTree(node)

proc extendAutomaton(letter: int) =
  inc stateCount
  let currentState = stateCount
  maxLength[currentState] = maxLength[lastState] + 1
  var walkState = lastState
  while walkState != 0:
    let edgeIndex = int(walkState) * alphabetSize + letter
    if nextTransition[edgeIndex] != 0:
      break
    nextTransition[edgeIndex] = currentState
    walkState = suffixLink[walkState]
  if walkState == 0:
    suffixLink[currentState] = rootState
  else:
    let targetState = nextTransition[int(walkState) * alphabetSize + letter]
    if maxLength[walkState] + 1 == maxLength[targetState]:
      suffixLink[currentState] = targetState
    else:
      inc stateCount
      let cloneState = stateCount
      maxLength[cloneState] = maxLength[walkState] + 1
      suffixLink[cloneState] = suffixLink[targetState]
      let targetBase = int(targetState) * alphabetSize
      let cloneBase = int(cloneState) * alphabetSize
      copyMem(addr nextTransition[cloneBase], addr nextTransition[targetBase], alphabetSize * sizeof(int32))
      accessTree(targetState)
      let oldLeft = leftChild[targetState]
      leftChild[cloneState] = oldLeft
      if oldLeft != 0:
        splayParent[oldLeft] = cloneState
      leftChild[targetState] = cloneState
      splayParent[cloneState] = targetState
      nodeValue[cloneState] = nodeValue[targetState]
      while walkState != 0:
        let edgeIndex = int(walkState) * alphabetSize + letter
        if nextTransition[edgeIndex] != targetState:
          break
        nextTransition[edgeIndex] = cloneState
        walkState = suffixLink[walkState]
      suffixLink[targetState] = cloneState
      suffixLink[currentState] = cloneState
  nodeValue[currentState] = 1
  let parentLink = suffixLink[currentState]
  accessTree(parentLink)
  nodeValue[parentLink] += 1
  lazyAdd[parentLink] += 1
  splayParent[currentState] = parentLink
  lastState = currentState

proc skipWhitespace(buffer: string, scanPos: var int) {.inline.} =
  let bufferLen = buffer.len
  while scanPos < bufferLen and int(buffer[scanPos]) <= 32:
    inc scanPos

proc nextInt(buffer: string, scanPos: var int): int64 =
  skipWhitespace(buffer, scanPos)
  let bufferLen = buffer.len
  var parsedValue: int64 = 0
  while scanPos < bufferLen:
    let digitValue = int(buffer[scanPos]) - zeroDigitCode
    if digitValue < 0 or digitValue > 9:
      break
    parsedValue = parsedValue * 10 + digitValue
    inc scanPos
  parsedValue

var inputData = newStringOfCap(655360)
var readChunk = newString(readChunkBytes)
while true:
  let bytesRead = readBuffer(stdin, addr readChunk[0], readChunkBytes)
  if bytesRead <= 0:
    break
  let prevLen = inputData.len
  inputData.setLen(prevLen + bytesRead)
  copyMem(addr inputData[prevLen], addr readChunk[0], bytesRead)

let inputLen = inputData.len
var scanPos = 0

skipWhitespace(inputData, scanPos)
while scanPos < inputLen:
  let charCode = int(inputData[scanPos])
  if charCode < lowerACode or charCode > lowerZCode:
    break
  extendAutomaton(charCode - lowerACode)
  inc scanPos

let queryCount = int(nextInt(inputData, scanPos))
let multiplierA = nextInt(inputData, scanPos)
let offsetB = nextInt(inputData, scanPos)

var outputBuffer = newStringOfCap(flushBlockBytes + 64)

for queryIndex in 0 ..< queryCount:
  skipWhitespace(inputData, scanPos)
  var matchState = rootState
  while scanPos < inputLen:
    let charCode = int(inputData[scanPos])
    if charCode < lowerACode or charCode > lowerZCode:
      break
    if matchState != 0:
      matchState = nextTransition[int(matchState) * alphabetSize + (charCode - lowerACode)]
    inc scanPos
  var matchCount: int32 = 0
  if matchState != 0:
    splayTree(matchState)
    matchCount = nodeValue[matchState]
  outputBuffer.add $matchCount
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
  if queryIndex + 1 < queryCount:
    let nextLetter = int((multiplierA * int64(matchCount) + offsetB) mod alphabetSize)
    extendAutomaton(nextLetter)

if outputBuffer.len > 0:
  stdout.write outputBuffer
