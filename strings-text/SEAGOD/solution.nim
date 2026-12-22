{.push checks: off.}
{.passC: "-O3".}

const
  flushThreshold = 1 shl 18
  allOneBits = not 0'u64
  asciiZero = 48

proc isSpace(symbol: char): bool {.inline.} =
  int(symbol) <= 32

proc readAllInput(): string =
  var lineBuffer = newStringOfCap(16384)
  result = newStringOfCap(262144)
  while readLine(stdin, lineBuffer):
    result.add(lineBuffer)
    result.add('\n')

proc nextInt(rawInput: string; cursor: var int; found: var bool): int =
  let totalLen = rawInput.len
  while cursor < totalLen and isSpace(rawInput[cursor]):
    cursor += 1
  if cursor >= totalLen:
    found = false
    return 0
  var value = 0
  while cursor < totalLen and not isSpace(rawInput[cursor]):
    value = value * 10 + (int(rawInput[cursor]) - asciiZero)
    cursor += 1
  found = true
  result = value

proc nextTokenRange(rawInput: string; cursor: var int; startPos: var int; endPos: var int) =
  let totalLen = rawInput.len
  while cursor < totalLen and isSpace(rawInput[cursor]):
    cursor += 1
  startPos = cursor
  while cursor < totalLen and not isSpace(rawInput[cursor]):
    cursor += 1
  endPos = cursor

proc main() =
  let rawInput = readAllInput()
  var cursor = 0
  var found = false
  var currentWords = newSeq[uint64](160)
  var nextWords = newSeq[uint64](160)
  var anfMasks: array[8, uint64]
  var outputBuffer = newStringOfCap(flushThreshold + 16384)

  while true:
    let bitCount = nextInt(rawInput, cursor, found)
    if not found:
      break
    var msgStart = 0
    var msgEnd = 0
    nextTokenRange(rawInput, cursor, msgStart, msgEnd)
    var ruleStart = 0
    var ruleEnd = 0
    nextTokenRange(rawInput, cursor, ruleStart, ruleEnd)
    let roundCount = nextInt(rawInput, cursor, found)

    let wordCount = (bitCount + 63) shr 6
    if wordCount > currentWords.len:
      currentWords.setLen(wordCount)
      nextWords.setLen(wordCount)

    for wordIndex in 0 ..< wordCount:
      currentWords[wordIndex] = 0'u64
    for charIndex in 0 ..< bitCount:
      if rawInput[msgStart + charIndex] == '1':
        let wordIndex = charIndex shr 6
        let bitIndex = charIndex and 63
        currentWords[wordIndex] = currentWords[wordIndex] or (1'u64 shl bitIndex)

    let lastWordIdx = wordCount - 1
    let lastBitIdx = (bitCount - 1) and 63
    let lastMask = allOneBits shr (63 - lastBitIdx)

    if roundCount > 0:
      for ruleIndex in 0 .. 7:
        anfMasks[ruleIndex] = if rawInput[ruleStart + ruleIndex] == '1': allOneBits else: 0'u64
      anfMasks[1] = anfMasks[1] xor anfMasks[0]
      anfMasks[3] = anfMasks[3] xor anfMasks[2]
      anfMasks[5] = anfMasks[5] xor anfMasks[4]
      anfMasks[7] = anfMasks[7] xor anfMasks[6]
      anfMasks[2] = anfMasks[2] xor anfMasks[0]
      anfMasks[3] = anfMasks[3] xor anfMasks[1]
      anfMasks[6] = anfMasks[6] xor anfMasks[4]
      anfMasks[7] = anfMasks[7] xor anfMasks[5]
      anfMasks[4] = anfMasks[4] xor anfMasks[0]
      anfMasks[5] = anfMasks[5] xor anfMasks[1]
      anfMasks[6] = anfMasks[6] xor anfMasks[2]
      anfMasks[7] = anfMasks[7] xor anfMasks[3]

      let coef0 = anfMasks[0]
      let coef1 = anfMasks[1]
      let coef2 = anfMasks[2]
      let coef3 = anfMasks[3]
      let coef4 = anfMasks[4]
      let coef5 = anfMasks[5]
      let coef6 = anfMasks[6]
      let coef7 = anfMasks[7]

      for roundIndex in 0 ..< roundCount:
        let firstCellBit = currentWords[0] and 1'u64
        var prevWordTail = (currentWords[lastWordIdx] shr lastBitIdx) and 1'u64
        var diffBits = 0'u64

        for wordIndex in 0 ..< lastWordIdx:
          let curWord = currentWords[wordIndex]
          let leftWord = (curWord shl 1) or prevWordTail
          let rightWord = (curWord shr 1) or (currentWords[wordIndex + 1] shl 63)
          prevWordTail = curWord shr 63
          let rightSlice0 = coef0 xor (coef1 and rightWord)
          let rightSlice1 = coef2 xor (coef3 and rightWord)
          let rightSlice2 = coef4 xor (coef5 and rightWord)
          let rightSlice3 = coef6 xor (coef7 and rightWord)
          let midSlice0 = rightSlice0 xor (rightSlice1 and curWord)
          let midSlice1 = rightSlice2 xor (rightSlice3 and curWord)
          let updatedWord = midSlice0 xor (midSlice1 and leftWord)
          nextWords[wordIndex] = updatedWord
          diffBits = diffBits or (updatedWord xor curWord)

        let curWord = currentWords[lastWordIdx]
        let leftWord = (curWord shl 1) or prevWordTail
        let rightWord = (curWord shr 1) or (firstCellBit shl lastBitIdx)
        let rightSlice0 = coef0 xor (coef1 and rightWord)
        let rightSlice1 = coef2 xor (coef3 and rightWord)
        let rightSlice2 = coef4 xor (coef5 and rightWord)
        let rightSlice3 = coef6 xor (coef7 and rightWord)
        let midSlice0 = rightSlice0 xor (rightSlice1 and curWord)
        let midSlice1 = rightSlice2 xor (rightSlice3 and curWord)
        let updatedWord = (midSlice0 xor (midSlice1 and leftWord)) and lastMask
        nextWords[lastWordIdx] = updatedWord
        diffBits = diffBits or (updatedWord xor curWord)

        swap(currentWords, nextWords)
        if diffBits == 0'u64:
          break

    let baseLen = outputBuffer.len
    outputBuffer.setLen(baseLen + bitCount + 1)
    var outPos = baseLen
    for wordIndex in 0 ..< lastWordIdx:
      let wordVal = currentWords[wordIndex]
      for bitIndex in 0 .. 63:
        outputBuffer[outPos] = char(asciiZero + int((wordVal shr bitIndex) and 1'u64))
        outPos += 1
    let tailWord = currentWords[lastWordIdx]
    for bitIndex in 0 .. lastBitIdx:
      outputBuffer[outPos] = char(asciiZero + int((tailWord shr bitIndex) and 1'u64))
      outPos += 1
    outputBuffer[outPos] = '\n'

    if outputBuffer.len >= flushThreshold:
      write(stdout, outputBuffer)
      outputBuffer.setLen(0)

  if outputBuffer.len > 0:
    write(stdout, outputBuffer)

main()
