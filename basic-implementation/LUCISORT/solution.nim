{.push checks: off.}
{.passC: "-O3".}

const
  readChunkBytes = 1 shl 20
  flushBlockBytes = 1 shl 18
  firstDigitCode = 48
  lastDigitCode = 57
  positionBits = 24
  positionMask = (1'u64 shl positionBits) - 1'u64
  radixBits = 12
  radixSize = 1 shl radixBits
  radixMask = uint64(radixSize - 1)
  insertionThreshold = 128

proc readAllInput(): string =
  result = ""
  var chunk = newString(readChunkBytes)
  while true:
    let bytesRead = stdin.readBuffer(addr chunk[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let prevLen = result.len
    result.setLen(prevLen + bytesRead)
    copyMem(addr result[prevLen], addr chunk[0], bytesRead)

proc readNextInt(inputData: string, scanPos: var int, hasToken: var bool): uint64 =
  let totalBytes = inputData.len
  while scanPos < totalBytes:
    let code = int(inputData[scanPos])
    if code >= firstDigitCode and code <= lastDigitCode:
      break
    inc scanPos
  if scanPos >= totalBytes:
    hasToken = false
    return 0'u64
  hasToken = true
  var parsedValue = 0'u64
  while scanPos < totalBytes:
    let digit = int(inputData[scanPos]) - firstDigitCode
    if digit < 0 or digit > 9:
      break
    parsedValue = parsedValue * 10'u64 + uint64(digit)
    inc scanPos
  return parsedValue

proc insertionSortEntries(entries: var seq[uint64], bookCount: int) =
  var i = 1
  while i < bookCount:
    let currentEntry = entries[i]
    var shiftIndex = i
    while shiftIndex > 0 and entries[shiftIndex - 1] > currentEntry:
      entries[shiftIndex] = entries[shiftIndex - 1]
      dec shiftIndex
    entries[shiftIndex] = currentEntry
    inc i

proc radixPass(
  srcEntries: var seq[uint64],
  dstEntries: var seq[uint64],
  bucketCounts: var array[radixSize, int],
  bookCount: int,
  bitShift: int
) =
  zeroMem(addr bucketCounts[0], radixSize * sizeof(int))
  for i in 0 ..< bookCount:
    let bucket = int((srcEntries[i] shr bitShift) and radixMask)
    inc bucketCounts[bucket]
  var runningOffset = 0
  for bucket in 0 ..< radixSize:
    let countHere = bucketCounts[bucket]
    bucketCounts[bucket] = runningOffset
    runningOffset += countHere
  for i in 0 ..< bookCount:
    let entry = srcEntries[i]
    let bucket = int((entry shr bitShift) and radixMask)
    let destIndex = bucketCounts[bucket]
    dstEntries[destIndex] = entry
    inc bucketCounts[bucket]

proc sortEntries(
  primaryEntries: var seq[uint64],
  scratchEntries: var seq[uint64],
  bucketCounts: var array[radixSize, int],
  bookCount: int,
  maxSerial: uint64
): bool =
  if bookCount <= insertionThreshold:
    insertionSortEntries(primaryEntries, bookCount)
    return false
  var remainingBits = maxSerial
  var bitShift = positionBits
  var inScratch = false
  while true:
    if inScratch:
      radixPass(scratchEntries, primaryEntries, bucketCounts, bookCount, bitShift)
    else:
      radixPass(primaryEntries, scratchEntries, bucketCounts, bookCount, bitShift)
    inScratch = not inScratch
    if remainingBits < uint64(radixSize):
      break
    remainingBits = remainingBits shr radixBits
    bitShift += radixBits
  return inScratch

proc countLuciferMoves(sortedEntries: seq[uint64], bookCount: int): int =
  let centerPos = (bookCount div 2) + 1
  var leftPrefix = 0
  while leftPrefix < bookCount:
    let bookPos = int(sortedEntries[leftPrefix] and positionMask)
    if bookPos > centerPos:
      break
    if leftPrefix > 0 and bookPos < int(sortedEntries[leftPrefix - 1] and positionMask):
      break
    inc leftPrefix
  var rightSuffix = bookCount + 1
  while rightSuffix > 1:
    let bookPos = int(sortedEntries[rightSuffix - 2] and positionMask)
    if bookPos < centerPos:
      break
    if rightSuffix <= bookCount and bookPos > int(sortedEntries[rightSuffix - 1] and positionMask):
      break
    dec rightSuffix
  let baseMoves = rightSuffix - leftPrefix - 1
  var extraMove = 0
  if leftPrefix >= 1 and int(sortedEntries[leftPrefix - 1] and positionMask) == centerPos:
    if int(sortedEntries[rightSuffix - 2] and positionMask) > centerPos:
      extraMove = 1
  elif rightSuffix <= bookCount and int(sortedEntries[rightSuffix - 1] and positionMask) == centerPos:
    if int(sortedEntries[leftPrefix] and positionMask) < centerPos:
      extraMove = 1
  elif int(sortedEntries[leftPrefix] and positionMask) < centerPos and
       int(sortedEntries[rightSuffix - 2] and positionMask) > centerPos:
    extraMove = 1
  return baseMoves + extraMove

proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  var hasToken = false
  let caseCount = int(readNextInt(inputData, scanPos, hasToken))
  if not hasToken:
    return
  var outputBuffer = newStringOfCap(flushBlockBytes + 64)
  var primaryEntries: seq[uint64] = @[]
  var scratchEntries: seq[uint64] = @[]
  var bucketCounts: array[radixSize, int]
  for caseIndex in 0 ..< caseCount:
    let bookCount = int(readNextInt(inputData, scanPos, hasToken))
    if not hasToken:
      break
    if bookCount <= 1:
      if bookCount == 1:
        discard readNextInt(inputData, scanPos, hasToken)
      outputBuffer.add("0\n")
      if outputBuffer.len >= flushBlockBytes:
        stdout.write(outputBuffer)
        outputBuffer.setLen(0)
      continue
    if primaryEntries.len < bookCount:
      primaryEntries.setLen(bookCount)
      scratchEntries.setLen(bookCount)
    var isSorted = true
    var prevSerial = 0'u64
    var maxSerial = 0'u64
    for posIndex in 1 .. bookCount:
      let serialValue = readNextInt(inputData, scanPos, hasToken)
      if posIndex > 1 and serialValue <= prevSerial:
        isSorted = false
      prevSerial = serialValue
      if serialValue > maxSerial:
        maxSerial = serialValue
      primaryEntries[posIndex - 1] = (serialValue shl positionBits) or uint64(posIndex)
    var answerMoves = 0
    if not isSorted:
      let inScratch = sortEntries(primaryEntries, scratchEntries, bucketCounts, bookCount, maxSerial)
      if inScratch:
        answerMoves = countLuciferMoves(scratchEntries, bookCount)
      else:
        answerMoves = countLuciferMoves(primaryEntries, bookCount)
    outputBuffer.add($answerMoves)
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

main()
