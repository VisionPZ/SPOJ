{.push checks: off.}
{.passC: "-O3".}

const firstDigitValue = 48

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  return value

let cowCount = nextInt(inputData, scanPos)

var cowOrder: seq[int] = newSeq[int](cowCount)
var cowPosition: seq[int] = newSeq[int](cowCount + 1)
for lineIndex in 0..<cowCount:
  let cow = nextInt(inputData, scanPos)
  cowOrder[lineIndex] = cow
  cowPosition[cow] = lineIndex

var fenwick: seq[int] = newSeq[int](cowCount + 1)

proc addCow(at: int) =
  var index = at
  while index <= cowCount:
    fenwick[index] += 1
    index += index and (-index)

proc countAtMost(at: int): int =
  var index = at
  var total = 0
  while index > 0:
    total += fenwick[index]
    index -= index and (-index)
  return total

var inversions = 0'i64
for seen in 0..<cowCount:
  let cow = cowOrder[seen]
  inversions += int64(seen - countAtMost(cow))
  addCow(cow)

var bestInversions = inversions
for cow in 1..<cowCount:
  inversions += int64(cowCount - 1 - 2 * cowPosition[cow])
  if inversions < bestInversions:
    bestInversions = inversions

var outputBuffer = ""
outputBuffer.add $bestInversions
outputBuffer.add '\n'
stdout.write outputBuffer
