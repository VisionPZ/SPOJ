{.push checks: off, stackTrace: off, lineTrace: off, assertions: off.}
{.passC: "-O3".}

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

let testCount = nextInt()
var outputBuffer = ""
for _ in 0..<testCount:
  let nodeCount = nextInt()
  let diameterLimit = nextInt()
  var adjacency = newSeq[seq[int]](nodeCount)
  for node in 0..<nodeCount:
    adjacency[node] = @[]
  for _ in 0..<nodeCount - 1:
    let edgeA = nextInt()
    let edgeB = nextInt()
    adjacency[edgeA].add edgeB
    adjacency[edgeB].add edgeA
  var parentOf = newSeq[int](nodeCount)
  for node in 0..<nodeCount:
    parentOf[node] = -2
  parentOf[0] = -1
  var visitOrder = newSeq[int](nodeCount)
  visitOrder[0] = 0
  var orderLength = 1
  var readIndex = 0
  while readIndex < orderLength:
    let node = visitOrder[readIndex]
    inc readIndex
    for neighbor in adjacency[node]:
      if parentOf[neighbor] == -2:
        parentOf[neighbor] = node
        visitOrder[orderLength] = neighbor
        inc orderLength
  var heightWays = newSeq[seq[int64]](nodeCount)
  var answer: int64 = 0
  for orderIndex in countdown(nodeCount - 1, 0):
    let node = visitOrder[orderIndex]
    var currentWays = newSeq[int64](diameterLimit + 1)
    currentWays[0] = 1
    for child in adjacency[node]:
      if parentOf[child] != node:
        continue
      let childWays = heightWays[child]
      var nextWays = newSeq[int64](diameterLimit + 1)
      for height in 0..diameterLimit:
        if currentWays[height] == 0:
          continue
        nextWays[height] += currentWays[height]
        for childHeight in 0..diameterLimit - 1:
          if childWays[childHeight] == 0:
            continue
          let attachedHeight = childHeight + 1
          if height + attachedHeight <= diameterLimit:
            let mergedHeight = if height > attachedHeight: height else: attachedHeight
            nextWays[mergedHeight] += currentWays[height] * childWays[childHeight]
      currentWays = nextWays
    heightWays[node] = currentWays
    for height in 0..diameterLimit:
      answer += currentWays[height]
  outputBuffer.add $answer
  outputBuffer.add '\n'
  if outputBuffer.len > 65536:
    stdout.write outputBuffer
    outputBuffer.setLen 0
stdout.write outputBuffer
