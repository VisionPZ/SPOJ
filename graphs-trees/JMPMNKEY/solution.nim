{.push checks: off.}
{.passC: "-O3".}

const firstDigitCode = 48
const flushBlockBytes = 1 shl 18
const maxVertices = 21
const maxStates = 1 shl maxVertices

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int, found: var bool): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  if pos >= data.len:
    found = false
    return 0
  found = true
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - firstDigitCode
    pos += 1
  return value

var outputBuffer = ""

proc flushOutput() =
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc appendInt(value: int) =
  appendOutput($value)

var seenStamp = newSeq[int32](maxStates)
var parentState = newSeq[int32](maxStates)
var parentShot = newSeq[uint8](maxStates)
var bfsQueue = newSeq[int32](maxStates)
var currentStamp: int32 = 0

var adjMask: array[maxVertices, int32]
var degree: array[maxVertices, int32]
var coreAlive: array[maxVertices, bool]
var coreDegree: array[maxVertices, int32]
var spineAlive: array[maxVertices, bool]
var activeVerts: array[maxVertices, int]
var prefixAdj: array[maxVertices + 1, int32]
var suffixAdj: array[maxVertices + 1, int32]
var answerShots = newSeq[int](0)

proc hasForbiddenSubtree(treeCount: int): bool =
  for u in 0..<treeCount:
    coreAlive[u] = degree[u] >= 2
    coreDegree[u] = 0
    spineAlive[u] = false
  for u in 0..<treeCount:
    if coreAlive[u]:
      var count: int32 = 0
      let mask = adjMask[u]
      for v in 0..<treeCount:
        if coreAlive[v] and (mask and (1'i32 shl v)) != 0:
          count += 1
      coreDegree[u] = count
      if count >= 2:
        spineAlive[u] = true
  for u in 0..<treeCount:
    if spineAlive[u]:
      var count: int32 = 0
      let mask = adjMask[u]
      for v in 0..<treeCount:
        if spineAlive[v] and (mask and (1'i32 shl v)) != 0:
          count += 1
      if count >= 3:
        return true
  return false

proc solveTree(treeCount: int): bool =
  currentStamp += 1
  if currentStamp == 0:
    for idx in 0..<maxStates:
      seenStamp[idx] = 0
    currentStamp = 1
  let fullMask = (1'i32 shl treeCount) - 1'i32
  seenStamp[fullMask] = currentStamp
  parentState[fullMask] = -1
  bfsQueue[0] = fullMask
  var head = 0
  var tail = 1
  var foundZero = false
  while head < tail and not foundZero:
    let state = bfsQueue[head]
    head += 1
    var bitCount = 0
    var runningAdj: int32 = 0
    for v in 0..<treeCount:
      if (state and (1'i32 shl v)) != 0:
        activeVerts[bitCount] = v
        prefixAdj[bitCount] = runningAdj
        runningAdj = runningAdj or adjMask[v]
        bitCount += 1
    let allAdj = runningAdj
    suffixAdj[bitCount] = 0
    for i in countdown(bitCount - 1, 0):
      suffixAdj[i] = suffixAdj[i + 1] or adjMask[activeVerts[i]]
    var nextIdx = 0
    for shot in 0..<treeCount:
      var nextMask = allAdj
      if nextIdx < bitCount and activeVerts[nextIdx] == shot:
        nextMask = prefixAdj[nextIdx] or suffixAdj[nextIdx + 1]
        nextIdx += 1
      if seenStamp[nextMask] != currentStamp:
        seenStamp[nextMask] = currentStamp
        parentState[nextMask] = state
        parentShot[nextMask] = uint8(shot)
        if nextMask == 0:
          foundZero = true
          break
        bfsQueue[tail] = nextMask
        tail += 1
  if not foundZero:
    return false
  answerShots.setLen 0
  var cursor: int32 = 0
  while cursor != fullMask:
    answerShots.add int(parentShot[cursor])
    cursor = parentState[cursor]
  return true

while true:
  var hasTreeCount = false
  var hasEdgeCount = false
  let treeCount = nextInt(inputData, scanPos, hasTreeCount)
  if not hasTreeCount:
    break
  let edgeCount = nextInt(inputData, scanPos, hasEdgeCount)
  if not hasEdgeCount:
    break
  if treeCount == 0 and edgeCount == 0:
    break
  for u in 0..<treeCount:
    adjMask[u] = 0
    degree[u] = 0
  for i in 0..<edgeCount:
    var hasU = false
    var hasV = false
    let leftTree = nextInt(inputData, scanPos, hasU)
    let rightTree = nextInt(inputData, scanPos, hasV)
    if hasU and hasV:
      adjMask[leftTree] = adjMask[leftTree] or (1'i32 shl rightTree)
      adjMask[rightTree] = adjMask[rightTree] or (1'i32 shl leftTree)
      degree[leftTree] += 1
      degree[rightTree] += 1
  if edgeCount != treeCount - 1:
    appendOutput("Impossible\n")
  elif treeCount == 1:
    appendOutput("1: 0\n")
  elif treeCount == 2:
    appendOutput("2: 0 0\n")
  elif hasForbiddenSubtree(treeCount):
    appendOutput("Impossible\n")
  elif not solveTree(treeCount):
    appendOutput("Impossible\n")
  else:
    appendInt(answerShots.len)
    appendOutput(":")
    for i in countdown(answerShots.len - 1, 0):
      outputBuffer.add ' '
      appendInt(answerShots[i])
    outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      flushOutput()

flushOutput()
