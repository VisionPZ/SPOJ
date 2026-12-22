{.push checks: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int): int64 =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    inc pos
  var value = 0'i64
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10'i64 + int64(int(data[pos]) - firstDigitValue)
    inc pos
  return value

proc countSetBits(mask: int): int =
  var bits = mask
  var count = 0
  while bits != 0:
    bits = bits and (bits - 1)
    inc count
  return count

let postCount = int(nextInt(inputData, scanPos))
let segmentCount = int(nextInt(inputData, scanPos))
let startX = nextInt(inputData, scanPos)
let startY = nextInt(inputData, scanPos)

var fenceX = 0'i64
var postY = newSeq[int64](postCount)
for postIndex in 0 ..< postCount:
  fenceX = nextInt(inputData, scanPos)
  postY[postIndex] = nextInt(inputData, scanPos)

for outerIndex in 1 ..< postCount:
  let keyY = postY[outerIndex]
  var insertIndex = outerIndex - 1
  while insertIndex >= 0 and postY[insertIndex] > keyY:
    postY[insertIndex + 1] = postY[insertIndex]
    dec insertIndex
  postY[insertIndex + 1] = keyY

var crossings = newSeq[uint8](segmentCount)
var crossLen = 0

var prevX = nextInt(inputData, scanPos)
var prevY = nextInt(inputData, scanPos)

for segmentIndex in 0 ..< segmentCount:
  let currX = nextInt(inputData, scanPos)
  let currY = nextInt(inputData, scanPos)
  let prevLeft = prevX < fenceX
  let currLeft = currX < fenceX
  if prevLeft != currLeft:
    var leftX = prevX
    var leftY = prevY
    var rightX = currX
    var rightY = currY
    if currLeft:
      leftX = currX
      leftY = currY
      rightX = prevX
      rightY = prevY
    let deltaX = rightX - leftX
    let deltaY = rightY - leftY
    let offsetX = fenceX - leftX
    let crossScaled = deltaY * offsetX
    var gapIndex = 0
    while gapIndex < postCount:
      if crossScaled > (postY[gapIndex] - leftY) * deltaX:
        inc gapIndex
      else:
        break
    let gapCode = uint8(gapIndex)
    if crossLen > 0 and crossings[crossLen - 1] == gapCode:
      dec crossLen
    else:
      crossings[crossLen] = gapCode
      inc crossLen
  prevX = currX
  prevY = currY

discard startX
discard startY

var minRemoved = postCount
if crossLen == 0:
  minRemoved = 0
else:
  let totalMasks = 1 shl postCount
  var masksBySize = newSeq[seq[int]](postCount + 1)
  for maskIndex in 1 ..< totalMasks - 1:
    let keptCount = countSetBits(maskIndex)
    masksBySize[keptCount].add maskIndex
  var gapMap = newSeq[uint8](postCount + 1)
  var stack = newSeq[uint8](crossLen)
  var found = false
  for targetKeep in countdown(postCount - 1, 1):
    for listIndex in 0 ..< masksBySize[targetKeep].len:
      let keepMask = masksBySize[targetKeep][listIndex]
      var mappedCount = 0'u8
      gapMap[0] = 0'u8
      for postIndex in 0 ..< postCount:
        if (keepMask and (1 shl postIndex)) != 0:
          inc mappedCount
        gapMap[postIndex + 1] = mappedCount
      var stackLen = 0
      var possible = true
      for crossIndex in 0 ..< crossLen:
        let mappedGap = gapMap[int(crossings[crossIndex])]
        if stackLen > 0 and stack[stackLen - 1] == mappedGap:
          dec stackLen
        else:
          stack[stackLen] = mappedGap
          inc stackLen
          if stackLen > crossLen - 1 - crossIndex:
            possible = false
            break
      if possible and stackLen == 0:
        minRemoved = postCount - targetKeep
        found = true
        break
    if found:
      break

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

appendOutput($minRemoved)
outputBuffer.add '\n'
if outputBuffer.len > 0:
  stdout.write outputBuffer
  outputBuffer.setLen 0
