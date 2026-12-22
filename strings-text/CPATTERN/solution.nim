{.push checks: off.}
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

let cowCount = nextInt()
let patternLength = nextInt()
let spotMax = nextInt()

var cowSpots = newSeq[int](cowCount)
for i in 0..<cowCount:
  cowSpots[i] = nextInt()

var patternRanks = newSeq[int](patternLength)
for i in 0..<patternLength:
  patternRanks[i] = nextInt()

var lessBefore = newSeq[int](patternLength)
var equalBefore = newSeq[int](patternLength)
var patternCount = newSeq[int](spotMax + 2)
for i in 0..<patternLength:
  var less = 0
  for rank in 1..<patternRanks[i]:
    less += patternCount[rank]
  lessBefore[i] = less
  equalBefore[i] = patternCount[patternRanks[i]]
  inc patternCount[patternRanks[i]]

var failure = newSeq[int](patternLength)
var windowCount = newSeq[int](spotMax + 2)
var matched = 0
for i in 1..<patternLength:
  while matched > 0:
    var less = 0
    for rank in 1..<patternRanks[i]:
      less += windowCount[rank]
    if less == lessBefore[matched] and windowCount[patternRanks[i]] == equalBefore[matched]:
      break
    let fallback = failure[matched - 1]
    for j in (i - matched)..(i - fallback - 1):
      dec windowCount[patternRanks[j]]
    matched = fallback
  inc matched
  inc windowCount[patternRanks[i]]
  failure[i] = matched

var answers: seq[int] = @[]
matched = 0
windowCount = newSeq[int](spotMax + 2)
for i in 0..<cowCount:
  while matched > 0:
    var less = 0
    for rank in 1..<cowSpots[i]:
      less += windowCount[rank]
    if less == lessBefore[matched] and windowCount[cowSpots[i]] == equalBefore[matched]:
      break
    let fallback = failure[matched - 1]
    for j in (i - matched)..(i - fallback - 1):
      dec windowCount[cowSpots[j]]
    matched = fallback
  inc matched
  inc windowCount[cowSpots[i]]
  if matched == patternLength:
    answers.add(i - patternLength + 2)
    let fallback = failure[patternLength - 1]
    for j in (i + 1 - patternLength)..(i - fallback):
      dec windowCount[cowSpots[j]]
    matched = fallback

var outputBuffer = ""
outputBuffer.add $answers.len
outputBuffer.add '\n'
for answer in answers:
  outputBuffer.add $answer
  outputBuffer.add '\n'
stdout.write outputBuffer
