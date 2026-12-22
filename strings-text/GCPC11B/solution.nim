{.push checks: off.}
{.passC: "-O3".}

const
  alphabetSize = 26
  maxWordCount = 48
  padBits = 1024
  padWords = 16
  maxStringLength = 1005
  maxHalfLength = 512
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  firstLetterValue = 97

var
  inputData: string
  scanPos: int
  outputBuffer: string
  firstSeq: array[maxStringLength, int]
  nearMask: array[alphabetSize, array[maxWordCount, uint64]]
  suffixArr: array[maxHalfLength, uint64]
  prevLastWord = padWords - 1

proc readAllInput() =
  var line = ""
  while readLine(stdin, line):
    inputData.add line
    inputData.add '\n'

proc nextInt(): int {.inline.} =
  let totalLen = inputData.len
  while scanPos < totalLen and inputData[scanPos] <= ' ':
    inc scanPos
  var value = 0
  while scanPos < totalLen:
    let ch = inputData[scanPos]
    if ch < '0' or ch > '9':
      break
    value = value * 10 + (int(ch) - firstDigitValue)
    inc scanPos
  value

proc readFirstSeq(seqLength: int) {.inline.} =
  let totalLen = inputData.len
  while scanPos < totalLen and inputData[scanPos] <= ' ':
    inc scanPos
  for idx in 0 ..< seqLength:
    firstSeq[idx] = int(inputData[scanPos + idx]) - firstLetterValue
  scanPos += seqLength

proc loadSecondSeq(seqLength: int) {.inline.} =
  let totalLen = inputData.len
  while scanPos < totalLen and inputData[scanPos] <= ' ':
    inc scanPos
  let lastWord = (seqLength - 1 + padBits) shr 6
  let clearEnd = (if lastWord > prevLastWord: lastWord else: prevLastWord)
  for letter in 0 ..< alphabetSize:
    for wordIdx in padWords .. clearEnd:
      nearMask[letter][wordIdx] = 0'u64
  prevLastWord = lastWord
  for idx in 0 ..< seqLength:
    let letter = int(inputData[scanPos + idx]) - firstLetterValue
    let bitPos = idx + padBits
    let wordIdx = bitPos shr 6
    let bitFlag = 1'u64 shl (bitPos and 63)
    nearMask[letter][wordIdx] = nearMask[letter][wordIdx] or bitFlag
    if letter > 0:
      nearMask[letter - 1][wordIdx] = nearMask[letter - 1][wordIdx] or bitFlag
    if letter < alphabetSize - 1:
      nearMask[letter + 1][wordIdx] = nearMask[letter + 1][wordIdx] or bitFlag
  scanPos += seqLength

proc maskAt(letter: int, bitPos: int): uint64 {.inline.} =
  let wordIdx = bitPos shr 6
  let bitOffset = bitPos and 63
  if bitOffset == 0:
    nearMask[letter][wordIdx]
  else:
    (nearMask[letter][wordIdx] shr bitOffset) or
      (nearMask[letter][wordIdx + 1] shl (64 - bitOffset))

proc hasSimilarHalf(seqLength: int): bool =
  let requiredLength = (seqLength + 1) shr 1
  let maxShift = seqLength - requiredLength
  var shiftStart = -maxShift
  while shiftStart <= maxShift:
    var suffixMask = maskAt(firstSeq[requiredLength - 1], requiredLength - 1 + shiftStart + padBits)
    suffixArr[requiredLength - 1] = suffixMask
    var deadLimit = -1
    var leftPos = requiredLength - 2
    while leftPos >= 0:
      suffixMask = suffixMask and maskAt(firstSeq[leftPos], leftPos + shiftStart + padBits)
      if suffixMask == 0'u64:
        deadLimit = leftPos
        break
      suffixArr[leftPos] = suffixMask
      dec leftPos
    if deadLimit < 0 and suffixArr[0] != 0'u64:
      return true
    if requiredLength < seqLength:
      var prefixMask = not 0'u64
      let lastOverlapStart = (if maxShift < requiredLength - 1: maxShift else: requiredLength - 1)
      var rightPos = requiredLength
      while rightPos < seqLength:
        prefixMask = prefixMask and maskAt(firstSeq[rightPos], rightPos + shiftStart + padBits)
        if prefixMask == 0'u64:
          break
        let startPos = rightPos - requiredLength + 1
        if startPos <= lastOverlapStart and startPos > deadLimit:
          if (suffixArr[startPos] and prefixMask) != 0'u64:
            return true
        inc rightPos
      if maxShift == requiredLength and prefixMask != 0'u64:
        return true
    shiftStart += 64
  false

proc appendVerdict(isPositive: bool) {.inline.} =
  if isPositive:
    outputBuffer.add "POSITIVE\n"
  else:
    outputBuffer.add "NEGATIVE\n"
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc solveAll() =
  readAllInput()
  let caseCount = nextInt()
  for caseIdx in 0 ..< caseCount:
    let seqLength = nextInt()
    readFirstSeq(seqLength)
    loadSecondSeq(seqLength)
    appendVerdict(hasSimilarHalf(seqLength))
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0

solveAll()
