{.push checks: off.}
{.passC: "-O3".}

import std/bitops

const flushBlockBytes = 1 shl 17
const readChunkBytes = 1 shl 20

var inputData = newString(0)
var readChunk = newString(readChunkBytes)
while true:
  let bytesRead = stdin.readBuffer(addr readChunk[0], readChunk.len)
  if bytesRead <= 0:
    break
  readChunk.setLen bytesRead
  inputData.add readChunk
  readChunk.setLen readChunkBytes

var outputBuffer = ""

var firstLetterCounts: array[26, int]
var secondLetterCounts: array[26, int]
var firstLetterMask = 0
var secondLetterMask = 0
var scanPos = 0
var pairPosition = 0

while scanPos < inputData.len:
  while scanPos < inputData.len and (inputData[scanPos] < 'a' or inputData[scanPos] > 'z'):
    scanPos += 1
  if scanPos >= inputData.len:
    break
  if pairPosition == 0:
    while scanPos < inputData.len and inputData[scanPos] >= 'a' and inputData[scanPos] <= 'z':
      let letterIndex = int(inputData[scanPos]) - 97
      firstLetterCounts[letterIndex] += 1
      firstLetterMask = firstLetterMask or (1 shl letterIndex)
      scanPos += 1
    pairPosition = 1
  else:
    while scanPos < inputData.len and inputData[scanPos] >= 'a' and inputData[scanPos] <= 'z':
      let letterIndex = int(inputData[scanPos]) - 97
      secondLetterCounts[letterIndex] += 1
      secondLetterMask = secondLetterMask or (1 shl letterIndex)
      scanPos += 1
    var sharedMask = firstLetterMask and secondLetterMask
    while sharedMask != 0:
      let lowBit = sharedMask and (-sharedMask)
      let letterIndex = countTrailingZeroBits(lowBit)
      let sharedCount = min(firstLetterCounts[letterIndex], secondLetterCounts[letterIndex])
      for repeatIndex in 0 ..< sharedCount:
        outputBuffer.add chr(97 + letterIndex)
      sharedMask = sharedMask xor lowBit
    outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
    var touchedMask = firstLetterMask or secondLetterMask
    while touchedMask != 0:
      let lowBit = touchedMask and (-touchedMask)
      let letterIndex = countTrailingZeroBits(lowBit)
      firstLetterCounts[letterIndex] = 0
      secondLetterCounts[letterIndex] = 0
      touchedMask = touchedMask xor lowBit
    firstLetterMask = 0
    secondLetterMask = 0
    pairPosition = 0

stdout.write outputBuffer
outputBuffer.setLen 0
