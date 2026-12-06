{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17
const maxLetters = 26
const maxWords = 16
const savedStride = maxLetters + 1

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
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return value

proc nextToken(data: string, pos: var int): string =
  while pos < data.len and data[pos] <= ' ':
    pos += 1
  var token = ""
  while pos < data.len and data[pos] > ' ':
    token.add data[pos]
    pos += 1
  return token

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

var currentWidth = 0
var currentHeight = 0
var cellCount = 0
var wordCount = 0
var maxDistance = 0
var distanceTable: seq[uint8]
var lessMasks: seq[uint64]
var fullMasks: seq[uint64]
var cellLetters: seq[seq[int]]
var letterOrder: seq[int]
var candidateMasks: seq[seq[uint64]]
var chosenSites: seq[int]
var siteOrder: seq[seq[int]]
var cachedWidth = -1
var cachedHeight = -1

proc allDistances() =
  distanceTable = newSeq[uint8](cellCount * cellCount)
  for row in 0 .. currentHeight - 1:
    for column in 0 .. currentWidth - 1:
      let firstCell = row * currentWidth + column
      for otherRow in 0 .. currentHeight - 1:
        for otherColumn in 0 .. currentWidth - 1:
          let secondCell = otherRow * currentWidth + otherColumn
          let manhattan = abs(row - otherRow) + abs(column - otherColumn)
          distanceTable[firstCell * cellCount + secondCell] = uint8(manhattan)

proc buildMasks() =
  lessMasks = newSeq[uint64](cellCount * (maxDistance + 2) * wordCount)
  fullMasks = newSeq[uint64](wordCount)
  for wordIndex in 0 .. wordCount - 1:
    fullMasks[wordIndex] = 0xFFFFFFFFFFFFFFFF'u64
  let remainder = cellCount mod 64
  if remainder != 0:
    fullMasks[wordCount - 1] = (uint64(1) shl remainder) - 1'u64
  var distanceCounts = newSeq[int](maxDistance + 2)
  var distanceOffsets = newSeq[int](maxDistance + 2)
  var orderedCells = newSeq[int](cellCount)
  var accumulated = newSeq[uint64](wordCount)
  for firstCell in 0 .. cellCount - 1:
    for distanceValue in 0 .. maxDistance:
      distanceCounts[distanceValue] = 0
    let rowBase = firstCell * cellCount
    for secondCell in 0 .. cellCount - 1:
      distanceCounts[int(distanceTable[rowBase + secondCell])] += 1
    var running = 0
    for distanceValue in 0 .. maxDistance:
      distanceOffsets[distanceValue] = running
      running += distanceCounts[distanceValue]
    for secondCell in 0 .. cellCount - 1:
      let distanceValue = int(distanceTable[rowBase + secondCell])
      orderedCells[distanceOffsets[distanceValue]] = secondCell
      distanceOffsets[distanceValue] += 1
    for wordIndex in 0 .. wordCount - 1:
      accumulated[wordIndex] = 0'u64
    let maskBase = firstCell * (maxDistance + 2) * wordCount
    var cellCursor = 0
    for distanceValue in 0 .. maxDistance:
      let baseIndex = maskBase + distanceValue * wordCount
      for wordIndex in 0 .. wordCount - 1:
        lessMasks[baseIndex + wordIndex] = accumulated[wordIndex]
      let cellEnd = cellCursor + distanceCounts[distanceValue]
      while cellCursor < cellEnd:
        let secondCell = orderedCells[cellCursor]
        accumulated[secondCell div 64] = accumulated[secondCell div 64] or
          (uint64(1) shl (secondCell mod 64))
        cellCursor += 1
    let lastIndex = maskBase + maxDistance * wordCount
    for wordIndex in 0 .. wordCount - 1:
      lessMasks[lastIndex + wordCount + wordIndex] = accumulated[wordIndex]

proc buildSiteOrder() =
  siteOrder = newSeq[seq[int]](maxLetters)
  for letterIndex in 0 .. maxLetters - 1:
    siteOrder[letterIndex] = newSeq[int](0)
    if cellLetters[letterIndex].len == 0:
      continue
    if cellLetters[letterIndex].len <= 12 or cellLetters[letterIndex].len > 200:
      for pixelCell in cellLetters[letterIndex]:
        siteOrder[letterIndex].add pixelCell
      continue
    var scores = newSeq[int](0)
    for candidateCell in cellLetters[letterIndex]:
      var worstDistance = 0
      for pixelCell in cellLetters[letterIndex]:
        let distanceValue = abs(candidateCell div currentWidth - pixelCell div currentWidth) +
                            abs(candidateCell mod currentWidth - pixelCell mod currentWidth)
        if distanceValue > worstDistance:
          worstDistance = distanceValue
      siteOrder[letterIndex].add candidateCell
      scores.add worstDistance
    var position = 1
    while position < siteOrder[letterIndex].len:
      let currentCell = siteOrder[letterIndex][position]
      let currentScore = scores[position]
      var insertAt = position
      while insertAt > 0 and scores[insertAt - 1] > currentScore:
        siteOrder[letterIndex][insertAt] = siteOrder[letterIndex][insertAt - 1]
        scores[insertAt] = scores[insertAt - 1]
        insertAt -= 1
      siteOrder[letterIndex][insertAt] = currentCell
      scores[insertAt] = currentScore
      position += 1

var greaterMask: array[maxWords, uint64]
var lesserMask: array[maxWords, uint64]
var boundaryMask: array[maxWords, uint64]
var savedMasks: seq[array[maxWords, uint64]]
var savedLetters: seq[int]
var assignedLetter: array[maxLetters, bool]
var remainingLetters = 0

proc popcount64(value: uint64): int =
  var bits = value
  bits = bits - ((bits shr 1) and 0x5555555555555555'u64)
  bits = (bits and 0x3333333333333333'u64) + ((bits shr 2) and 0x3333333333333333'u64)
  bits = (bits + (bits shr 4)) and 0x0F0F0F0F0F0F0F0F'u64
  return int((bits * 0x0101010101010101'u64) shr 56)

proc candidateCount(letterIndex: int): int =
  var total = 0
  for wordIndex in 0 .. wordCount - 1:
    total += popcount64(candidateMasks[letterIndex][wordIndex])
  return total

proc pickLetter(): int =
  var bestLetter = -1
  var bestCount = 1 shl 30
  for letterIndex in 0 .. maxLetters - 1:
    if assignedLetter[letterIndex] or cellLetters[letterIndex].len == 0:
      continue
    let count = candidateCount(letterIndex)
    if count < bestCount:
      bestCount = count
      bestLetter = letterIndex
      if count <= 1:
        break
  return bestLetter

proc searchSites(depth: int): bool =
  if remainingLetters == 0:
    return true
  let currentLetter = pickLetter()
  if currentLetter < 0:
    return false
  for orderIndex in 0 .. siteOrder[currentLetter].len - 1:
    let siteCell = siteOrder[currentLetter][orderIndex]
    if (candidateMasks[currentLetter][siteCell div 64] and
        (uint64(1) shl (siteCell mod 64))) == 0'u64:
      continue
    for wordIndex in 0 .. wordCount - 1:
      greaterMask[wordIndex] = fullMasks[wordIndex]
      lesserMask[wordIndex] = fullMasks[wordIndex]
    for pixelCell in cellLetters[currentLetter]:
      let distanceValue = int(distanceTable[pixelCell * cellCount + siteCell])
      let baseIndex = (pixelCell * (maxDistance + 2) + distanceValue) * wordCount
      for wordIndex in 0 .. wordCount - 1:
        greaterMask[wordIndex] = greaterMask[wordIndex] and
          (fullMasks[wordIndex] xor lessMasks[baseIndex + wordIndex])
        lesserMask[wordIndex] = lesserMask[wordIndex] and
          (fullMasks[wordIndex] xor lessMasks[baseIndex + wordCount + wordIndex])
    var feasible = true
    var futureIndex = 0
    for futureLetter in 0 .. maxLetters - 1:
      if futureLetter == currentLetter or assignedLetter[futureLetter] or
          cellLetters[futureLetter].len == 0:
        continue
      if futureLetter > currentLetter:
        for wordIndex in 0 .. wordCount - 1:
          boundaryMask[wordIndex] = greaterMask[wordIndex]
      else:
        for wordIndex in 0 .. wordCount - 1:
          boundaryMask[wordIndex] = lesserMask[wordIndex]
      for pixelCell in cellLetters[futureLetter]:
        let distanceValue = int(distanceTable[pixelCell * cellCount + siteCell])
        let baseIndex = (pixelCell * (maxDistance + 2) + distanceValue) * wordCount
        if currentLetter < futureLetter:
          for wordIndex in 0 .. wordCount - 1:
            boundaryMask[wordIndex] = boundaryMask[wordIndex] and
              lessMasks[baseIndex + wordIndex]
        else:
          for wordIndex in 0 .. wordCount - 1:
            boundaryMask[wordIndex] = boundaryMask[wordIndex] and
              lessMasks[baseIndex + wordCount + wordIndex]
      var hasCandidate = false
      let saveIndex = depth * savedStride + futureIndex
      savedLetters[saveIndex] = futureLetter
      for wordIndex in 0 .. wordCount - 1:
        savedMasks[saveIndex][wordIndex] = candidateMasks[futureLetter][wordIndex]
        candidateMasks[futureLetter][wordIndex] = candidateMasks[futureLetter][wordIndex] and
          boundaryMask[wordIndex]
        if candidateMasks[futureLetter][wordIndex] != 0'u64:
          hasCandidate = true
      futureIndex += 1
      if not hasCandidate:
        feasible = false
        break
    if feasible:
      chosenSites[currentLetter] = siteCell
      assignedLetter[currentLetter] = true
      remainingLetters -= 1
      if searchSites(depth + 1):
        return true
      remainingLetters += 1
      assignedLetter[currentLetter] = false
      chosenSites[currentLetter] = -1
    for undoIndex in 0 .. futureIndex - 1:
      let saveIndex = depth * savedStride + undoIndex
      let undoLetter = savedLetters[saveIndex]
      for wordIndex in 0 .. wordCount - 1:
        candidateMasks[undoLetter][wordIndex] = savedMasks[saveIndex][wordIndex]
  return false

savedMasks = newSeq[array[maxWords, uint64]](savedStride * savedStride)
savedLetters = newSeq[int](savedStride * savedStride)

var caseNumber = 0
while true:
  currentWidth = nextInt(inputData, scanPos)
  currentHeight = nextInt(inputData, scanPos)
  if currentWidth == 0 and currentHeight == 0:
    break
  caseNumber += 1
  cellCount = currentWidth * currentHeight
  wordCount = (cellCount + 63) div 64
  maxDistance = currentWidth + currentHeight - 2
  var diagram = newSeq[string](0)
  for row in 0 .. currentHeight - 1:
    diagram.add nextToken(inputData, scanPos)
  cellLetters = newSeq[seq[int]](maxLetters)
  for letterIndex in 0 .. maxLetters - 1:
    cellLetters[letterIndex] = newSeq[int](0)
  for row in 0 .. currentHeight - 1:
    for column in 0 .. currentWidth - 1:
      let letterIndex = int(diagram[row][column]) - 97
      cellLetters[letterIndex].add row * currentWidth + column
  letterOrder = newSeq[int](0)
  for letterIndex in 0 .. maxLetters - 1:
    if cellLetters[letterIndex].len > 0:
      letterOrder.add letterIndex
  candidateMasks = newSeq[seq[uint64]](maxLetters)
  for letterIndex in 0 .. maxLetters - 1:
    candidateMasks[letterIndex] = newSeq[uint64](wordCount)
  for letterIndex in 0 .. maxLetters - 1:
    for pixelCell in cellLetters[letterIndex]:
      candidateMasks[letterIndex][pixelCell div 64] = candidateMasks[letterIndex][pixelCell div 64] or
        (uint64(1) shl (pixelCell mod 64))
  chosenSites = newSeq[int](maxLetters)
  for letterIndex in 0 .. maxLetters - 1:
    chosenSites[letterIndex] = -1
  if cachedWidth != currentWidth or cachedHeight != currentHeight:
    allDistances()
    buildMasks()
    cachedWidth = currentWidth
    cachedHeight = currentHeight
  buildSiteOrder()
  for letterIndex in 0 .. maxLetters - 1:
    assignedLetter[letterIndex] = cellLetters[letterIndex].len == 0
  remainingLetters = letterOrder.len
  discard searchSites(0)
  appendOutput("Case " & $caseNumber & ":\n")
  for letterIndex in 0 .. maxLetters - 1:
    if chosenSites[letterIndex] < 0:
      continue
    let siteCell = chosenSites[letterIndex]
    appendOutput(chr(letterIndex + 97) & " " & $(siteCell mod currentWidth) & " " &
      $(siteCell div currentWidth) & "\n")
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
