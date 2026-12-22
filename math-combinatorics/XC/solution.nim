{.push checks: off.}
{.passC: "-O3".}

const firstPrime: uint64 = 998244353'u64
const secondPrime: uint64 = 1004535809'u64
const primitiveRoot: uint64 = 3'u64
const maxCardValue = 13000
const maxFftLen = 65536
const firstDigitValue = 48
const flushBlockBytes = 1 shl 18

type
  PolyBuf = array[maxFftLen, uint32]
  RootTable = array[maxFftLen, uint32]

var fwdRootsFirst: RootTable
var invRootsFirst: RootTable
var fwdRootsSecond: RootTable
var invRootsSecond: RootTable
var bitRev: array[maxFftLen, int32]
var polyOne: PolyBuf
var polyTwo: PolyBuf
var polyThree: PolyBuf
var polyFour: PolyBuf
var combinedFirst: PolyBuf
var combinedSecond: PolyBuf
var cards: array[maxCardValue, int32]
var present: array[maxCardValue + 1, bool]

proc modPow(baseValue: uint64, exponentValue: uint64, modulus: uint64): uint64 =
  var base = baseValue mod modulus
  var exponent = exponentValue
  var product: uint64 = 1'u64
  while exponent > 0'u64:
    if (exponent and 1'u64) == 1'u64:
      product = (product * base) mod modulus
    base = (base * base) mod modulus
    exponent = exponent shr 1
  result = product

proc buildBitRev(fftLen: int) =
  let halfLen = fftLen shr 1
  bitRev[0] = 0
  var idx = 1
  while idx < fftLen:
    bitRev[idx] = (bitRev[idx shr 1] shr 1) or int32((idx and 1) * halfLen)
    idx += 1

proc buildRoots(roots: var RootTable, modulus: uint64, invert: bool) =
  var halfLen = 1
  while halfLen < maxFftLen:
    var stepRoot = modPow(primitiveRoot, (modulus - 1'u64) div uint64(halfLen shl 1), modulus)
    if invert:
      stepRoot = modPow(stepRoot, modulus - 2'u64, modulus)
    var currentRoot: uint64 = 1'u64
    var offset = 0
    while offset < halfLen:
      roots[halfLen + offset] = uint32(currentRoot)
      currentRoot = (currentRoot * stepRoot) mod modulus
      offset += 1
    halfLen = halfLen shl 1

proc addMod[ModPrime: static[uint64]](leftVal: uint64, rightVal: uint64): uint64 {.inline.} =
  var total = leftVal + rightVal
  if total >= ModPrime:
    total -= ModPrime
  result = total

proc subMod[ModPrime: static[uint64]](leftVal: uint64, rightVal: uint64): uint64 {.inline.} =
  if leftVal >= rightVal:
    result = leftVal - rightVal
  else:
    result = leftVal + ModPrime - rightVal

proc nttTransform[ModPrime: static[uint64]](values: var PolyBuf, roots: var RootTable,
                                            fftLen: int, invert: bool) =
  let modulus32 = (when ModPrime == firstPrime: 998244353'u32 else: 1004535809'u32)
  var idx = 0
  while idx < fftLen:
    let revIdx = int(bitRev[idx])
    if idx < revIdx:
      let savedVal = values[idx]
      values[idx] = values[revIdx]
      values[revIdx] = savedVal
    idx += 1
  var halfLen = 1
  while halfLen < fftLen:
    let blockStep = halfLen shl 1
    var blockStart = 0
    while blockStart < fftLen:
      var offset = 0
      while offset < halfLen:
        let leftPos = blockStart + offset
        let rightPos = leftPos + halfLen
        let leftVal = values[leftPos]
        let rightVal = uint32((uint64(values[rightPos]) * uint64(roots[halfLen + offset])) mod ModPrime)
        var sumVal = leftVal + rightVal
        if sumVal >= modulus32:
          sumVal -= modulus32
        values[leftPos] = sumVal
        if leftVal >= rightVal:
          values[rightPos] = leftVal - rightVal
        else:
          values[rightPos] = leftVal + modulus32 - rightVal
        offset += 1
      blockStart += blockStep
    halfLen = blockStep
  if invert:
    let invLen = modPow(uint64(fftLen), ModPrime - 2'u64, ModPrime)
    idx = 0
    while idx < fftLen:
      values[idx] = uint32((uint64(values[idx]) * invLen) mod ModPrime)
      idx += 1

proc solvePrime[ModPrime: static[uint64]](cardCount: int, targetSize: int, fftLen: int,
                                          fwdRoots: var RootTable, invRoots: var RootTable,
                                          combined: var PolyBuf) =
  let wrapMask = fftLen - 1
  zeroMem(addr polyOne[0], fftLen * 4)
  if targetSize >= 3:
    zeroMem(addr polyTwo[0], fftLen * 4)
  if targetSize >= 4:
    zeroMem(addr polyThree[0], fftLen * 4)
  if targetSize >= 5:
    zeroMem(addr polyFour[0], fftLen * 4)
  var cardIdx = 0
  while cardIdx < cardCount:
    let cardVal = int(cards[cardIdx])
    polyOne[cardVal and wrapMask] += 1'u32
    if targetSize >= 3:
      polyTwo[(cardVal shl 1) and wrapMask] += 1'u32
    if targetSize >= 4:
      polyThree[(cardVal * 3) and wrapMask] += 1'u32
    if targetSize >= 5:
      polyFour[(cardVal shl 2) and wrapMask] += 1'u32
    cardIdx += 1
  nttTransform[ModPrime](polyOne, fwdRoots, fftLen, false)
  if targetSize >= 3:
    nttTransform[ModPrime](polyTwo, fwdRoots, fftLen, false)
  if targetSize >= 4:
    nttTransform[ModPrime](polyThree, fwdRoots, fftLen, false)
  if targetSize >= 5:
    nttTransform[ModPrime](polyFour, fwdRoots, fftLen, false)
  var freqIdx = 0
  if targetSize == 2:
    while freqIdx < fftLen:
      let freqOne = uint64(polyOne[freqIdx])
      combined[freqIdx] = uint32((freqOne * freqOne) mod ModPrime)
      freqIdx += 1
  elif targetSize == 3:
    while freqIdx < fftLen:
      let freqOne = uint64(polyOne[freqIdx])
      let freqTwo = uint64(polyTwo[freqIdx])
      let sqOne = (freqOne * freqOne) mod ModPrime
      let termCube = (sqOne * freqOne) mod ModPrime
      let termPair = ((3'u64 * freqOne) mod ModPrime * freqTwo) mod ModPrime
      combined[freqIdx] = uint32(subMod[ModPrime](termCube, termPair))
      freqIdx += 1
  elif targetSize == 4:
    while freqIdx < fftLen:
      let freqOne = uint64(polyOne[freqIdx])
      let freqTwo = uint64(polyTwo[freqIdx])
      let freqThree = uint64(polyThree[freqIdx])
      let sqOne = (freqOne * freqOne) mod ModPrime
      let fourthOne = (sqOne * sqOne) mod ModPrime
      let sqTwo = (freqTwo * freqTwo) mod ModPrime
      let termTwoOneOne = ((6'u64 * sqOne) mod ModPrime * freqTwo) mod ModPrime
      let termThreeOne = ((8'u64 * freqOne) mod ModPrime * freqThree) mod ModPrime
      let termTwoTwo = (3'u64 * sqTwo) mod ModPrime
      var accum = subMod[ModPrime](fourthOne, termTwoOneOne)
      accum = addMod[ModPrime](accum, termThreeOne)
      accum = addMod[ModPrime](accum, termTwoTwo)
      combined[freqIdx] = uint32(accum)
      freqIdx += 1
  else:
    while freqIdx < fftLen:
      let freqOne = uint64(polyOne[freqIdx])
      let freqTwo = uint64(polyTwo[freqIdx])
      let freqThree = uint64(polyThree[freqIdx])
      let freqFour = uint64(polyFour[freqIdx])
      let sqOne = (freqOne * freqOne) mod ModPrime
      let cubeOne = (sqOne * freqOne) mod ModPrime
      let fifthOne = (cubeOne * sqOne) mod ModPrime
      let sqTwo = (freqTwo * freqTwo) mod ModPrime
      let termCubeTwo = ((10'u64 * cubeOne) mod ModPrime * freqTwo) mod ModPrime
      let termSqThree = ((20'u64 * sqOne) mod ModPrime * freqThree) mod ModPrime
      let termOneSqTwo = ((15'u64 * freqOne) mod ModPrime * sqTwo) mod ModPrime
      let termOneFour = ((30'u64 * freqOne) mod ModPrime * freqFour) mod ModPrime
      let termTwoThree = ((20'u64 * freqTwo) mod ModPrime * freqThree) mod ModPrime
      var accum = subMod[ModPrime](fifthOne, termCubeTwo)
      accum = addMod[ModPrime](accum, termSqThree)
      accum = addMod[ModPrime](accum, termOneSqTwo)
      accum = subMod[ModPrime](accum, termOneFour)
      accum = subMod[ModPrime](accum, termTwoThree)
      combined[freqIdx] = uint32(accum)
      freqIdx += 1
  nttTransform[ModPrime](combined, invRoots, fftLen, true)
  var divisor: uint64 = 2'u64
  var sparseCoeff: uint64 = ModPrime - 1'u64
  if targetSize == 3:
    divisor = 6'u64
    sparseCoeff = 2'u64
  elif targetSize == 4:
    divisor = 24'u64
    sparseCoeff = ModPrime - 6'u64
  elif targetSize == 5:
    divisor = 120'u64
    sparseCoeff = 24'u64
  cardIdx = 0
  while cardIdx < cardCount:
    let cardVal = int(cards[cardIdx])
    let wrappedPos = (cardVal * targetSize) and wrapMask
    combined[wrappedPos] = uint32(addMod[ModPrime](uint64(combined[wrappedPos]), sparseCoeff))
    cardIdx += 1
  let invDivisor = modPow(divisor, ModPrime - 2'u64, ModPrime)
  var idx = 0
  while idx < fftLen:
    combined[idx] = uint32((uint64(combined[idx]) * invDivisor) mod ModPrime)
    idx += 1

proc readAllInput(): string =
  result = ""
  var lineBuf = ""
  while readLine(stdin, lineBuf):
    result.add lineBuf
    result.add '\n'

proc nextInt(inputData: string, scanPos: var int): int =
  let totalLen = inputData.len
  while scanPos < totalLen:
    let digitVal = int(inputData[scanPos]) - firstDigitValue
    if digitVal >= 0 and digitVal <= 9:
      break
    scanPos += 1
  var parsedVal = 0
  while scanPos < totalLen:
    let digitVal = int(inputData[scanPos]) - firstDigitValue
    if digitVal < 0 or digitVal > 9:
      break
    parsedVal = parsedVal * 10 + digitVal
    scanPos += 1
  result = parsedVal

proc flushIfFull(outputBuffer: var string) {.inline.} =
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc main() =
  buildRoots(fwdRootsFirst, firstPrime, false)
  buildRoots(invRootsFirst, firstPrime, true)
  buildRoots(fwdRootsSecond, secondPrime, false)
  buildRoots(invRootsSecond, secondPrime, true)
  let invFirstModSecond = modPow(firstPrime, secondPrime - 2'u64, secondPrime)
  var cachedFftLen = 0
  let inputData = readAllInput()
  var scanPos = 0
  let caseCount = nextInt(inputData, scanPos)
  var outputBuffer = newStringOfCap(flushBlockBytes + 1024)
  var caseNumber = 1
  while caseNumber <= caseCount:
    let cardCount = nextInt(inputData, scanPos)
    let targetSize = nextInt(inputData, scanPos)
    var maxCard = 0
    var topCards: array[5, int]
    var lowCards: array[5, int]
    for slot in 0 .. 4:
      topCards[slot] = 0
      lowCards[slot] = maxCardValue + 1
    var cardIdx = 0
    while cardIdx < cardCount:
      let cardVal = nextInt(inputData, scanPos)
      cards[cardIdx] = int32(cardVal)
      if cardVal > maxCard:
        maxCard = cardVal
      if targetSize >= 2 and targetSize <= 5:
        if cardVal > topCards[targetSize - 1]:
          var insertPos = targetSize - 1
          while insertPos > 0 and cardVal > topCards[insertPos - 1]:
            topCards[insertPos] = topCards[insertPos - 1]
            insertPos -= 1
          topCards[insertPos] = cardVal
        if cardVal < lowCards[targetSize - 1]:
          var insertPos = targetSize - 1
          while insertPos > 0 and cardVal < lowCards[insertPos - 1]:
            lowCards[insertPos] = lowCards[insertPos - 1]
            insertPos -= 1
          lowCards[insertPos] = cardVal
      cardIdx += 1
    outputBuffer.add "Case #"
    outputBuffer.add $caseNumber
    outputBuffer.add ":\n"
    if cardCount >= targetSize and targetSize >= 1:
      if targetSize == 1:
        zeroMem(addr present[0], maxCard + 1)
        cardIdx = 0
        while cardIdx < cardCount:
          present[int(cards[cardIdx])] = true
          cardIdx += 1
        var cardVal = 1
        while cardVal <= maxCard:
          if present[cardVal]:
            outputBuffer.add $cardVal
            outputBuffer.add ": 1\n"
            flushIfFull(outputBuffer)
          cardVal += 1
      else:
        var minSum = 0
        var maxSum = 0
        var slot = 0
        while slot < targetSize:
          minSum += lowCards[slot]
          maxSum += topCards[slot]
          slot += 1
        var fftLen = 1
        while fftLen <= maxSum:
          fftLen = fftLen shl 1
        if fftLen != cachedFftLen:
          buildBitRev(fftLen)
          cachedFftLen = fftLen
        solvePrime[firstPrime](cardCount, targetSize, fftLen, fwdRootsFirst, invRootsFirst, combinedFirst)
        if targetSize >= 4:
          solvePrime[secondPrime](cardCount, targetSize, fftLen, fwdRootsSecond, invRootsSecond, combinedSecond)
          var sumValue = minSum
          while sumValue <= maxSum:
            let remFirst = uint64(combinedFirst[sumValue])
            let remSecond = uint64(combinedSecond[sumValue])
            let diffVal = subMod[secondPrime](remSecond, remFirst mod secondPrime)
            let liftFactor = (diffVal * invFirstModSecond) mod secondPrime
            let wayCount = remFirst + liftFactor * firstPrime
            if wayCount > 0'u64:
              outputBuffer.add $sumValue
              outputBuffer.add ": "
              outputBuffer.add $wayCount
              outputBuffer.add '\n'
              flushIfFull(outputBuffer)
            sumValue += 1
        else:
          var sumValue = minSum
          while sumValue <= maxSum:
            let wayCount = combinedFirst[sumValue]
            if wayCount > 0'u32:
              outputBuffer.add $sumValue
              outputBuffer.add ": "
              outputBuffer.add $wayCount
              outputBuffer.add '\n'
              flushIfFull(outputBuffer)
            sumValue += 1
    outputBuffer.add '\n'
    flushIfFull(outputBuffer)
    caseNumber += 1
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0

main()
