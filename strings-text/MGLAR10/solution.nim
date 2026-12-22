{.push checks: off, stackTrace: off, lineTrace: off, assertions: off.}
{.passC: "-O3".}

var inputData = ""
var lineBuffer = ""
while readLine(stdin, lineBuffer):
  inputData.add lineBuffer
  inputData.add ' '

var scanPos = 0

proc readInt(): int =
  while scanPos < inputData.len and inputData[scanPos] notin {'0'..'9'}:
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    value = value * 10 + (int(inputData[scanPos]) - 48)
    inc scanPos
  value

proc readWord(start: var int, wordLength: var int) =
  while scanPos < inputData.len and (inputData[scanPos] < 'a' or inputData[scanPos] > 'z'):
    inc scanPos
  start = scanPos
  while scanPos < inputData.len and inputData[scanPos] >= 'a' and inputData[scanPos] <= 'z':
    inc scanPos
  wordLength = scanPos - start

var outputBuffer = ""
while true:
  let wordCount = readInt()
  if wordCount == 0:
    break
  var wordStart = newSeq[int](wordCount)
  var wordLength = newSeq[int](wordCount)
  var totalLength = 0
  for index in 0..<wordCount:
    readWord(wordStart[index], wordLength[index])
    totalLength += wordLength[index]
  let nodeCapacity = totalLength + 1
  var transitions = newSeq[int32](nodeCapacity * 26)
  var failure = newSeq[int32](nodeCapacity)
  var parentNode = newSeq[int32](nodeCapacity)
  var bestHere = newSeq[int32](nodeCapacity)
  var chainBest = newSeq[int32](nodeCapacity)
  var terminal = newSeq[bool](nodeCapacity)
  var queue = newSeq[int32](nodeCapacity)
  var nodeCount = 1
  for index in 0..<wordCount:
    var node = 0
    for offset in 0..<wordLength[index]:
      let letter = int(inputData[wordStart[index] + offset]) - 97
      let slot = node * 26 + letter
      let child = transitions[slot]
      if child == 0:
        transitions[slot] = int32(nodeCount)
        parentNode[nodeCount] = int32(node)
        node = nodeCount
        inc nodeCount
      else:
        node = int(child)
    terminal[node] = true
  var head = 0
  var tail = 0
  for letter in 0..25:
    let child = transitions[letter]
    if child != 0:
      queue[tail] = child
      inc tail
  var answer = 0
  while head < tail:
    let node = int(queue[head])
    inc head
    let failNode = int(failure[node])
    var endHere = 0
    if terminal[node]:
      var base = int(bestHere[int(parentNode[node])])
      if int(chainBest[failNode]) > base:
        base = int(chainBest[failNode])
      endHere = base + 1
    var inherited = int(chainBest[failNode])
    if endHere > inherited:
      inherited = endHere
    chainBest[node] = int32(inherited)
    var bestValue = int(bestHere[int(parentNode[node])])
    if inherited > bestValue:
      bestValue = inherited
    bestHere[node] = int32(bestValue)
    if inherited > answer:
      answer = inherited
    for letter in 0..25:
      let slot = node * 26 + letter
      let child = transitions[slot]
      if child != 0:
        failure[int(child)] = transitions[failNode * 26 + letter]
        queue[tail] = child
        inc tail
      else:
        transitions[slot] = transitions[failNode * 26 + letter]
  outputBuffer.add $answer
  outputBuffer.add '\n'
stdout.write outputBuffer
