{.push checks: off.}
{.passC: "-O3".}

import bitops

const flushBlockBytes = 1 shl 17
const maximumValue = 100000
const bucketCount = (maximumValue + 63) div 64

proc readStreamBytes(): string =
  var resultText = ""
  var chunk = newString(1 shl 16)
  while true:
    let got = readBuffer(stdin, addr chunk[0], chunk.len)
    if got <= 0:
      break
    let oldLength = resultText.len
    resultText.setLen(oldLength + got)
    copyMem(addr resultText[oldLength], addr chunk[0], got)
  return resultText

var inputData = readStreamBytes()
var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return value

var sizeCounts = newSeq[int32](maximumValue + 1)
var priceCounts = newSeq[int32](maximumValue + 1)
var sizeBits = newSeq[uint64](bucketCount)
var priceBits = newSeq[uint64](bucketCount)
var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

while true:
  let classCount = nextInt(inputData, scanPos)
  if classCount == 0:
    break
  var firstSizeWord = bucketCount - 1
  var lastSizeWord = 0
  var firstPriceWord = bucketCount - 1
  var lastPriceWord = 0
  for indexValue in 0 .. classCount - 1:
    let value = nextInt(inputData, scanPos)
    sizeCounts[value] += 1
    let wordIndex = value shr 6
    sizeBits[wordIndex] = sizeBits[wordIndex] or (1'u64 shl (value and 63))
    if wordIndex < firstSizeWord:
      firstSizeWord = wordIndex
    if wordIndex > lastSizeWord:
      lastSizeWord = wordIndex
  for indexValue in 0 .. classCount - 1:
    let value = nextInt(inputData, scanPos)
    priceCounts[value] += 1
    let wordIndex = value shr 6
    priceBits[wordIndex] = priceBits[wordIndex] or (1'u64 shl (value and 63))
    if wordIndex < firstPriceWord:
      firstPriceWord = wordIndex
    if wordIndex > lastPriceWord:
      lastPriceWord = wordIndex
  var sizeWord = firstSizeWord
  var priceWord = lastPriceWord
  var totalCost: int64 = 0
  while sizeWord <= lastSizeWord and priceWord >= firstPriceWord:
    while sizeWord <= lastSizeWord and sizeBits[sizeWord] == 0'u64:
      sizeWord += 1
    while priceWord >= firstPriceWord and priceBits[priceWord] == 0'u64:
      priceWord -= 1
    if sizeWord > lastSizeWord or priceWord < firstPriceWord:
      break
    let sizeValue = (sizeWord shl 6) + countTrailingZeroBits(sizeBits[sizeWord])
    let priceValue = (priceWord shl 6) + 63 - countLeadingZeroBits(priceBits[priceWord])
    let sharedCount = min(sizeCounts[sizeValue], priceCounts[priceValue])
    totalCost += int64(sharedCount) * int64(sizeValue) * int64(priceValue)
    sizeCounts[sizeValue] -= sharedCount
    priceCounts[priceValue] -= sharedCount
    if sizeCounts[sizeValue] == 0:
      sizeBits[sizeWord] = sizeBits[sizeWord] and not (1'u64 shl (sizeValue and 63))
    if priceCounts[priceValue] == 0:
      priceBits[priceWord] = priceBits[priceWord] and not (1'u64 shl (priceValue and 63))
  appendOutput($totalCost)
  appendOutput("\n")

stdout.write outputBuffer
outputBuffer.setLen 0
