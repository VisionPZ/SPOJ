{.push checks: off.}
{.passC: "-O3".}
import algorithm

const
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  lastDigitValue = 57
  unreachableState = int16(-1)

proc nextInt(inputData: string, scanPos: var int): int =
  let dataLen = inputData.len
  while scanPos < dataLen:
    let byteVal = int(inputData[scanPos])
    if byteVal >= firstDigitValue and byteVal <= lastDigitValue:
      break
    inc scanPos
  var parsedVal = 0
  while scanPos < dataLen:
    let byteVal = int(inputData[scanPos])
    if byteVal < firstDigitValue or byteVal > lastDigitValue:
      break
    parsedVal = parsedVal * 10 + (byteVal - firstDigitValue)
    inc scanPos
  result = parsedVal

proc flushBuffer(outputBuffer: var string) =
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

proc minExcess(prices: var seq[int], limitPerTraveler: int, totalSum: int): int =
  if totalSum <= limitPerTraveler:
    return 0
  prices.sort(system.cmp[int])
  let rowStride = limitPerTraveler + 1
  var bestThird = newSeq[int16](rowStride * rowStride)
  for idx in 0 ..< bestThird.len:
    bestThird[idx] = unreachableState
  bestThird[0] = 0'i16
  let fullCornerIndex = limitPerTraveler * rowStride + limitPerTraveler
  var prefixSum = 0
  for price in prices:
    var maxFirst = prefixSum div 3
    if maxFirst > limitPerTraveler:
      maxFirst = limitPerTraveler
    for firstCap in countdown(maxFirst, 0):
      let rowBase = firstCap * rowStride
      var maxSecond = (prefixSum - firstCap) div 2
      if maxSecond > limitPerTraveler:
        maxSecond = limitPerTraveler
      for secondCap in countdown(maxSecond, firstCap):
        let thirdCap = int(bestThird[rowBase + secondCap])
        if thirdCap < 0:
          continue
        var nextFirst = firstCap + price
        if nextFirst > limitPerTraveler:
          nextFirst = limitPerTraveler
        var targetIndex: int
        var targetThird: int
        if nextFirst <= secondCap:
          targetIndex = nextFirst * rowStride + secondCap
          targetThird = thirdCap
        elif nextFirst <= thirdCap:
          targetIndex = secondCap * rowStride + nextFirst
          targetThird = thirdCap
        else:
          targetIndex = secondCap * rowStride + thirdCap
          targetThird = nextFirst
        if targetThird > int(bestThird[targetIndex]):
          bestThird[targetIndex] = int16(targetThird)
        var nextSecond = secondCap + price
        if nextSecond > limitPerTraveler:
          nextSecond = limitPerTraveler
        if nextSecond <= thirdCap:
          targetIndex = rowBase + nextSecond
          targetThird = thirdCap
        else:
          targetIndex = rowBase + thirdCap
          targetThird = nextSecond
        if targetThird > int(bestThird[targetIndex]):
          bestThird[targetIndex] = int16(targetThird)
        var nextThird = thirdCap + price
        if nextThird > limitPerTraveler:
          nextThird = limitPerTraveler
        if nextThird > int(bestThird[rowBase + secondCap]):
          bestThird[rowBase + secondCap] = int16(nextThird)
    prefixSum += price
    if int(bestThird[fullCornerIndex]) == limitPerTraveler:
      return totalSum - 3 * limitPerTraveler
  var bestCappedSum = 0
  for firstCap in 0 .. limitPerTraveler:
    let rowBase = firstCap * rowStride
    for secondCap in firstCap .. limitPerTraveler:
      let thirdCap = int(bestThird[rowBase + secondCap])
      if thirdCap >= 0:
        let cappedSum = firstCap + secondCap + thirdCap
        if cappedSum > bestCappedSum:
          bestCappedSum = cappedSum
  result = totalSum - bestCappedSum

proc main() =
  var inputData = ""
  var lineBuffer = ""
  while readLine(stdin, lineBuffer):
    inputData.add(lineBuffer)
    inputData.add('\n')
  var scanPos = 0
  let itemCount = nextInt(inputData, scanPos)
  let limitPerTraveler = nextInt(inputData, scanPos)
  let taxPercent = nextInt(inputData, scanPos)
  var prices = newSeq[int](itemCount)
  var totalSum = 0
  for idx in 0 ..< itemCount:
    let price = nextInt(inputData, scanPos)
    prices[idx] = price
    totalSum += price
  let excessAmount = minExcess(prices, limitPerTraveler, totalSum)
  let dutyCents = excessAmount * taxPercent
  let wholePart = dutyCents div 100
  let fracPart = dutyCents mod 100
  var outputBuffer = ""
  outputBuffer.add($wholePart)
  outputBuffer.add('.')
  if fracPart < 10:
    outputBuffer.add('0')
  outputBuffer.add($fracPart)
  outputBuffer.add('\n')
  if outputBuffer.len >= flushBlockBytes:
    flushBuffer(outputBuffer)
  flushBuffer(outputBuffer)

main()
