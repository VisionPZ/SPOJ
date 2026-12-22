{.push checks: off, stackTrace: off, lineTrace: off, assertions: off.}
{.passC: "-O3".}

const emptyMark = -1
const mixedMark = -2

var inputData = ""
var lineBuffer = ""
while readLine(stdin, lineBuffer):
  inputData.add lineBuffer
  inputData.add ' '

var scanPos = 0

proc nextInt(): int =
  while scanPos < inputData.len and inputData[scanPos] notin {'0'..'9'}:
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    value = value * 10 + (int(inputData[scanPos]) - 48)
    inc scanPos
  value

var perm: seq[int]
var suffixMin: seq[int]
var dsuParent: seq[int]
var dsuSize: seq[int]
var dsuParity: seq[int]
var segRep: seq[int]
var segParity: seq[int]
var segLazy: seq[bool]
var segHas: seq[bool]
var compId: seq[int]
var compParity: seq[int]
var baseColor: seq[int]
var fixedCount: seq[int]
var posOfValue: seq[int]

proc findRoot(x: int): int =
  if dsuParent[x] != x:
    let above = dsuParent[x]
    dsuParent[x] = findRoot(above)
    dsuParity[x] = dsuParity[x] xor dsuParity[above]
  dsuParent[x]

proc unionPair(x, y, want: int): bool =
  var rootX = findRoot(x)
  var parX = dsuParity[x]
  var rootY = findRoot(y)
  var parY = dsuParity[y]
  if rootX == rootY:
    return (parX xor parY) == want
  if dsuSize[rootX] < dsuSize[rootY]:
    let swapRoot = rootX
    rootX = rootY
    rootY = swapRoot
    let swapPar = parX
    parX = parY
    parY = swapPar
  dsuParent[rootY] = rootX
  dsuParity[rootY] = parX xor parY xor want
  dsuSize[rootX] = dsuSize[rootX] + dsuSize[rootY]
  true

proc pull(v: int) =
  let left = 2 * v
  let right = 2 * v + 1
  if segRep[left] == emptyMark:
    segRep[v] = segRep[right]
    segParity[v] = segParity[right]
  elif segRep[right] == emptyMark:
    segRep[v] = segRep[left]
    segParity[v] = segParity[left]
  elif segRep[left] == mixedMark or segRep[right] == mixedMark:
    segRep[v] = mixedMark
  else:
    let rootLeft = findRoot(segRep[left])
    let parLeft = dsuParity[segRep[left]]
    let rootRight = findRoot(segRep[right])
    let parRight = dsuParity[segRep[right]]
    if rootLeft == rootRight and (parLeft xor segParity[left]) == (parRight xor segParity[right]):
      segRep[v] = segRep[left]
      segParity[v] = segParity[left]
    else:
      segRep[v] = mixedMark

proc push(v: int) =
  if segLazy[v]:
    for child in 2 * v .. 2 * v + 1:
      if segHas[child]:
        segRep[child] = segRep[v]
        segParity[child] = segParity[v]
        segLazy[child] = true
    segLazy[v] = false

proc rangeMerge(v, tl, tr, ql, qr, element: int): bool =
  if qr <= tl or tr <= ql:
    return true
  if ql <= tl and tr <= qr and segRep[v] != mixedMark:
    if segRep[v] != emptyMark:
      if not unionPair(segRep[v], element, segParity[v] xor 1):
        return false
      segRep[v] = element
      segParity[v] = 1
      segLazy[v] = true
    return true
  if tr - tl == 1:
    return true
  push(v)
  let tm = (tl + tr) div 2
  if not rangeMerge(2 * v, tl, tm, ql, qr, element):
    return false
  if not rangeMerge(2 * v + 1, tm, tr, ql, qr, element):
    return false
  pull(v)
  true

proc pointSet(v, tl, tr, p, element: int) =
  segHas[v] = true
  if tr - tl == 1:
    segRep[v] = element
    segParity[v] = 0
    segLazy[v] = false
    return
  push(v)
  let tm = (tl + tr) div 2
  if p < tm:
    pointSet(2 * v, tl, tm, p, element)
  else:
    pointSet(2 * v + 1, tm, tr, p, element)
  pull(v)

var outputBuffer = ""
var stackB: seq[int]
var stackC: seq[int]
var ops: seq[char]

proc flushOutput() =
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc emitAnswer(feasible: bool) =
  if not feasible:
    outputBuffer.add '0'
  else:
    for index in 0 ..< ops.len:
      if index > 0:
        outputBuffer.add ' '
      outputBuffer.add ops[index]
  outputBuffer.add '\n'
  if outputBuffer.len >= 65536:
    flushOutput()

proc tryPush(elementIndex, stackColor: int): bool =
  let component = compId[elementIndex]
  baseColor[component] == -1 or (baseColor[component] xor compParity[elementIndex]) == stackColor

proc doPush(elementIndex, stackColor: int) =
  let component = compId[elementIndex]
  if baseColor[component] == -1:
    baseColor[component] = stackColor xor compParity[elementIndex]
  fixedCount[component] = fixedCount[component] + 1

proc doPop(elementIndex: int) =
  let component = compId[elementIndex]
  fixedCount[component] = fixedCount[component] - 1
  if fixedCount[component] == 0:
    baseColor[component] = -1

proc solveCase(n: int) =
  suffixMin = newSeq[int](n + 1)
  suffixMin[n] = 1 shl 29
  for j in countdown(n - 1, 0):
    suffixMin[j] = min(perm[j], suffixMin[j + 1])

  dsuParent = newSeq[int](n)
  dsuSize = newSeq[int](n)
  dsuParity = newSeq[int](n)
  for i in 0 ..< n:
    dsuParent[i] = i
    dsuSize[i] = 1

  let segLen = 4 * n
  segRep = newSeq[int](segLen)
  segParity = newSeq[int](segLen)
  segLazy = newSeq[bool](segLen)
  segHas = newSeq[bool](segLen)
  for i in 0 ..< segLen:
    segRep[i] = emptyMark

  var feasible = true
  for j in 0 ..< n:
    let leftValue = suffixMin[j + 1]
    let rightValue = perm[j]
    if leftValue < rightValue:
      if not rangeMerge(1, 0, n, leftValue - 1, rightValue - 1, j):
        feasible = false
        break
    pointSet(1, 0, n, perm[j] - 1, j)

  if not feasible:
    emitAnswer(false)
    return

  var rootLabel = newSeq[int](n)
  for i in 0 ..< n:
    rootLabel[i] = -1
  compId = newSeq[int](n)
  compParity = newSeq[int](n)
  var componentCount = 0
  for i in 0 ..< n:
    let root = findRoot(i)
    if rootLabel[root] == -1:
      rootLabel[root] = componentCount
      inc componentCount
    compId[i] = rootLabel[root]
    compParity[i] = dsuParity[i]

  baseColor = newSeq[int](componentCount)
  fixedCount = newSeq[int](componentCount)
  for i in 0 ..< componentCount:
    baseColor[i] = -1

  posOfValue = newSeq[int](n + 1)
  for i in 0 ..< n:
    posOfValue[perm[i]] = i

  stackB = @[]
  stackC = @[]
  ops = @[]
  var pushedCount = 0
  var nextNeeded = 1
  while ops.len < 2 * n:
    if pushedCount < n and (stackB.len == 0 or stackB[stackB.len - 1] > perm[pushedCount]) and tryPush(pushedCount, 0):
      doPush(pushedCount, 0)
      stackB.add perm[pushedCount]
      inc pushedCount
      ops.add 'a'
    elif stackB.len > 0 and stackB[stackB.len - 1] == nextNeeded:
      doPop(posOfValue[nextNeeded])
      discard stackB.pop()
      inc nextNeeded
      ops.add 'b'
    elif pushedCount < n and (stackC.len == 0 or stackC[stackC.len - 1] > perm[pushedCount]) and tryPush(pushedCount, 1):
      doPush(pushedCount, 1)
      stackC.add perm[pushedCount]
      inc pushedCount
      ops.add 'c'
    elif stackC.len > 0 and stackC[stackC.len - 1] == nextNeeded:
      doPop(posOfValue[nextNeeded])
      discard stackC.pop()
      inc nextNeeded
      ops.add 'd'
    else:
      emitAnswer(false)
      return

  emitAnswer(true)

let caseCount = nextInt()
for _ in 0 ..< caseCount:
  let n = nextInt()
  perm = newSeq[int](n)
  for i in 0 ..< n:
    perm[i] = nextInt()
  solveCase(n)

flushOutput()
