{.push checks: off, stackTrace: off, lineTrace: off, assertions: off.}
{.passC: "-O3".}

const maxDraws = 30
const maxSongs = 75
const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
const decimalDigits = 7
const decimalScale = 10000000

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add ' '

var scanPos = 0

proc nextInt(): int =
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + int(inputData[scanPos]) - firstDigitValue
    inc scanPos
  value

let caseCount = nextInt()
var songs = newSeq[int](caseCount)
var morningLow = newSeq[int](caseCount)
var morningHigh = newSeq[int](caseCount)
var nightLow = newSeq[int](caseCount)
var nightHigh = newSeq[int](caseCount)
for index in 0..<caseCount:
  songs[index] = nextInt()
  morningLow[index] = nextInt()
  morningHigh[index] = nextInt()
  nightLow[index] = nextInt()
  nightHigh[index] = nextInt()

var casesBySongs: array[maxSongs + 1, seq[int]]
for index in 0..<caseCount:
  casesBySongs[songs[index]].add index

var answerValue = newSeq[float](caseCount)
var answerImpossible = newSeq[bool](caseCount)
var expected = newSeq[float](maxSongs + 1)
var heardBefore = newSeq[float](maxSongs + 1)

for songCount in 1..maxSongs:
  if casesBySongs[songCount].len == 0:
    continue
  let rowCount = maxDraws + 1
  var offsets = newSeq[int](songCount + 1)
  var tableSize = 0
  for rest in 0..songCount:
    offsets[rest] = tableSize
    tableSize += rowCount * (rest + 1)
  var table = newSeq[float](tableSize)
  var drawProb = newSeq[float]((songCount + 1) * (songCount + 1))
  for rest in 1..songCount:
    for position in 0..<((songCount + 1) * (rest + 1)):
      drawProb[position] = 0.0
    drawProb[0] = 1.0
    for played in 0..<songCount:
      let oldBase = songCount - rest - played
      let rowBase = played * (rest + 1)
      let nextBase = rowBase + (rest + 1)
      for drawnNew in 0..min(played, rest):
        let probability = drawProb[rowBase + drawnNew]
        if probability == 0.0:
          continue
        let newRemain = rest - drawnNew
        let oldRemain = oldBase + drawnNew
        let totalWeight = newRemain + 2 * oldRemain
        if totalWeight == 0:
          continue
        if newRemain > 0:
          drawProb[nextBase + drawnNew + 1] += probability * float(newRemain) / float(totalWeight)
        if oldRemain > 0:
          drawProb[nextBase + drawnNew] += probability * float(2 * oldRemain) / float(totalWeight)
    let base = offsets[rest]
    for draws in 0..maxDraws:
      let source = min(draws, songCount)
      for drawnNew in 0..rest:
        var accumulated = 0.0
        if draws > 0:
          accumulated = table[base + (draws - 1) * (rest + 1) + drawnNew]
        accumulated += drawProb[source * (rest + 1) + drawnNew]
        table[base + draws * (rest + 1) + drawnNew] = accumulated
  for caseIndex in casesBySongs[songCount]:
    let p1 = morningLow[caseIndex]
    let q1 = morningHigh[caseIndex]
    let p2 = nightLow[caseIndex]
    let q2 = nightHigh[caseIndex]
    if q1 == 0 and q2 == 0:
      answerImpossible[caseIndex] = true
      continue
    expected[0] = 0.0
    heardBefore[0] = 0.0
    let morningSpan = float(q1 - p1 + 1)
    let nightSpan = float(q2 - p2 + 1)
    for rest in 1..songCount:
      let base = offsets[rest]
      let width = rest + 1
      let morningHighBase = base + q1 * width
      let nightHighBase = base + q2 * width
      var morningLowBase = 0
      var nightLowBase = 0
      if p1 > 0:
        morningLowBase = base + (p1 - 1) * width
      if p2 > 0:
        nightLowBase = base + (p2 - 1) * width
      var morningSelf = table[morningHighBase]
      var nightSelf = table[nightHighBase]
      if p1 > 0:
        morningSelf -= table[morningLowBase]
      if p2 > 0:
        nightSelf -= table[nightLowBase]
      morningSelf /= morningSpan
      nightSelf /= nightSpan
      var progressSum = 0.0
      var nightSum = 0.0
      for drawnNew in 1..rest:
        var morningProb = table[morningHighBase + drawnNew]
        var nightProb = table[nightHighBase + drawnNew]
        if p1 > 0:
          morningProb -= table[morningLowBase + drawnNew]
        if p2 > 0:
          nightProb -= table[nightLowBase + drawnNew]
        progressSum += morningProb / morningSpan * heardBefore[rest - drawnNew]
        nightSum += nightProb / nightSpan * expected[rest - drawnNew]
      let stayFactor = 1.0 - morningSelf * nightSelf
      expected[rest] = (1.0 + progressSum + morningSelf * nightSum) / stayFactor
      heardBefore[rest] = nightSum + nightSelf * expected[rest]
    answerValue[caseIndex] = expected[songCount]

var outputBuffer = ""
for index in 0..<caseCount:
  outputBuffer.add "Case "
  outputBuffer.add $(index + 1)
  outputBuffer.add ": "
  if answerImpossible[index]:
    outputBuffer.add "IMPOSSIBLE"
  else:
    let scaled = answerValue[index] * float(decimalScale)
    let rounded = int64(scaled + 0.5)
    outputBuffer.add $(rounded div int64(decimalScale))
    outputBuffer.add '.'
    var fractionText = $(rounded mod int64(decimalScale))
    while fractionText.len < decimalDigits:
      fractionText = "0" & fractionText
    outputBuffer.add fractionText
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
stdout.write outputBuffer
