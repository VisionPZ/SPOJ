{.push checks: off, stackTrace: off, lineTrace: off, assertions: off.}
{.passC: "-O3".}

import algorithm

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

const answerModulus = 100000000

proc compareIntervals(first, second: (int, int)): int =
  if first[0] != second[0]:
    if first[0] < second[0]: -1 else: 1
  elif first[1] != second[1]:
    if first[1] < second[1]: -1 else: 1
  else:
    0

proc compareRightPairs(first, second: (int, int)): int =
  if first[0] != second[0]:
    if first[0] < second[0]: -1 else: 1
  elif first[1] != second[1]:
    if first[1] < second[1]: -1 else: 1
  else:
    0

var outputBuffer = ""

while true:
  let dayLength = nextInt()
  let activityCount = nextInt()
  if dayLength == 0 and activityCount == 0:
    break

  var intervals = newSeq[(int, int)](activityCount)
  for index in 0..<activityCount:
    let startTime = nextInt()
    let finishTime = nextInt()
    intervals[index] = (startTime, finishTime)
  intervals.sort(compareIntervals)

  var leftBound = newSeq[int](activityCount)
  var rightBound = newSeq[int](activityCount)
  for index in 0..<activityCount:
    leftBound[index] = intervals[index][0]
    rightBound[index] = intervals[index][1]

  var answer = 0
  for index in 0..<activityCount:
    if leftBound[index] == 0 and rightBound[index] == dayLength:
      answer = (answer + 1) mod answerModulus

  var pairCount = newSeq[seq[int]](activityCount)
  for index in 0..<activityCount:
    pairCount[index] = newSeq[int](activityCount)

  var orderedByRight = newSeq[(int, int)](activityCount)
  for lastIndex in 0..<activityCount:
    for previousIndex in 0..<lastIndex:
      if leftBound[previousIndex] == 0 and leftBound[lastIndex] > 0 and
         leftBound[lastIndex] <= rightBound[previousIndex] and
         rightBound[lastIndex] > rightBound[previousIndex]:
        pairCount[previousIndex][lastIndex] =
          (pairCount[previousIndex][lastIndex] + 1) mod answerModulus

    if rightBound[lastIndex] == dayLength:
      for previousIndex in 0..<lastIndex:
        answer = (answer + pairCount[previousIndex][lastIndex]) mod answerModulus

    var orderedLength = 0
    for slot in 0..<activityCount:
      orderedByRight[slot] = (high(int), -1)
    for previousIndex in 0..<lastIndex:
      if pairCount[previousIndex][lastIndex] > 0:
        orderedByRight[orderedLength] = (rightBound[previousIndex], previousIndex)
        inc orderedLength
    if orderedLength > 1:
      sort(orderedByRight, compareRightPairs)

    var pointer = 0
    var runningSum = 0
    for nextIndex in (lastIndex + 1)..<activityCount:
      while pointer < orderedLength and
            orderedByRight[pointer][0] < leftBound[nextIndex]:
        runningSum = (runningSum + pairCount[orderedByRight[pointer][1]][lastIndex]) mod answerModulus
        inc pointer
      if leftBound[nextIndex] > leftBound[lastIndex] and
         rightBound[nextIndex] > rightBound[lastIndex] and
         leftBound[nextIndex] <= rightBound[lastIndex]:
        pairCount[lastIndex][nextIndex] =
          (pairCount[lastIndex][nextIndex] + runningSum) mod answerModulus

  outputBuffer.add $answer
  outputBuffer.add '\n'

stdout.write outputBuffer
