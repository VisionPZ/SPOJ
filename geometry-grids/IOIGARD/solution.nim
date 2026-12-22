{.push checks: off, stackTrace: off, lineTrace: off, assertions: off.}
{.passC: "-O3".}

const maxSide = 250
const infinitePerimeter = 1 shl 29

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

proc shortestRowSpan(rowCounts: var array[maxSide, int], rowTotal, target: int): int =
  var start = 0
  var windowSum = 0
  result = infinitePerimeter
  for finish in 0..<rowTotal:
    windowSum += rowCounts[finish]
    while windowSum > target:
      windowSum -= rowCounts[start]
      inc start
    if windowSum == target:
      while rowCounts[start] == 0:
        inc start
      let span = finish - start + 1
      if span < result:
        result = span

proc collectBest(cellCounts: seq[int], sideA, sideB, target: int,
                 prefixBest, suffixBest: var seq[int]) =
  var rightBest = newSeq[int](sideA)
  var leftBest = newSeq[int](sideA)
  for index in 0..<sideA:
    rightBest[index] = infinitePerimeter
    leftBest[index] = infinitePerimeter
  var rowCounts: array[maxSide, int]
  for right in 0..<sideA:
    for line in 0..<sideB:
      rowCounts[line] = 0
    for left in countdown(right, 0):
      let columnBase = left * sideB
      for line in 0..<sideB:
        rowCounts[line] += cellCounts[columnBase + line]
      let span = shortestRowSpan(rowCounts, sideB, target)
      if span < infinitePerimeter:
        let perimeter = 2 * (right - left + 1) + 2 * span
        if perimeter < rightBest[right]:
          rightBest[right] = perimeter
        if perimeter < leftBest[left]:
          leftBest[left] = perimeter
  prefixBest[0] = rightBest[0]
  for index in 1..<sideA:
    prefixBest[index] = min(prefixBest[index - 1], rightBest[index])
  suffixBest[sideA - 1] = leftBest[sideA - 1]
  for index in countdown(sideA - 2, 0):
    suffixBest[index] = min(suffixBest[index + 1], leftBest[index])

let gardenLength = nextInt()
let gardenWidth = nextInt()
let roseCount = nextInt()
let rosesPerArea = nextInt()

var cellCounts = newSeq[int](gardenLength * gardenWidth)
for _ in 0..<roseCount:
  let column = nextInt() - 1
  let row = nextInt() - 1
  inc cellCounts[column * gardenWidth + row]

var transposedCounts = newSeq[int](gardenLength * gardenWidth)
for column in 0..<gardenLength:
  for row in 0..<gardenWidth:
    transposedCounts[row * gardenLength + column] = cellCounts[column * gardenWidth + row]

var answer = infinitePerimeter

if gardenLength > 1:
  var verticalPrefix = newSeq[int](gardenLength)
  var verticalSuffix = newSeq[int](gardenLength)
  collectBest(cellCounts, gardenLength, gardenWidth, rosesPerArea, verticalPrefix, verticalSuffix)
  for split in 0..<gardenLength - 1:
    if verticalPrefix[split] < infinitePerimeter and verticalSuffix[split + 1] < infinitePerimeter:
      answer = min(answer, verticalPrefix[split] + verticalSuffix[split + 1])

if gardenWidth > 1:
  var horizontalPrefix = newSeq[int](gardenWidth)
  var horizontalSuffix = newSeq[int](gardenWidth)
  collectBest(transposedCounts, gardenWidth, gardenLength, rosesPerArea, horizontalPrefix, horizontalSuffix)
  for split in 0..<gardenWidth - 1:
    if horizontalPrefix[split] < infinitePerimeter and horizontalSuffix[split + 1] < infinitePerimeter:
      answer = min(answer, horizontalPrefix[split] + horizontalSuffix[split + 1])

if answer >= infinitePerimeter:
  stdout.write "NO\n"
else:
  stdout.write $answer
  stdout.write "\n"
