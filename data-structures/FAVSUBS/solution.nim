{.push checks: off.}
{.passC: "-O3".}

const
  ColorOffset = 2000000
  ColorRange = 4000001
  MaxHair = 100005
  MaxFavorites = 1005
  InChunk = 1 shl 18
  OutChunk = 1 shl 18

var
  colorSlot: array[ColorRange, int16]
  hairColors: array[MaxHair, int32]
  favoriteSlots: array[MaxFavorites, int32]
  slotFreq: array[MaxFavorites, int32]
  outputBuffer = newString(OutChunk)
  outputPos = 0

proc readBulkInput(): string =
  var data = newString(InChunk)
  var totalLen = 0
  while true:
    if totalLen + InChunk > data.len:
      data.setLen(data.len * 2)
    let bytesRead = stdin.readBuffer(addr data[totalLen], InChunk)
    if bytesRead <= 0:
      break
    totalLen += bytesRead
  data.setLen(totalLen)
  return data

proc nextInt(buf: string; pos: var int; value: var int): bool {.inline.} =
  let totalLen = buf.len
  while pos < totalLen and buf[pos] <= ' ':
    inc pos
  if pos >= totalLen:
    return false
  var negative = false
  if buf[pos] == '-':
    negative = true
    inc pos
  elif buf[pos] == '+':
    inc pos
  var acc = 0
  while pos < totalLen:
    let digit = ord(buf[pos]) - ord('0')
    if digit < 0 or digit > 9:
      break
    acc = acc * 10 + digit
    inc pos
  value = if negative: -acc else: acc
  return true

proc flushOutput() =
  if outputPos > 0:
    discard stdout.writeBuffer(addr outputBuffer[0], outputPos)
    outputPos = 0

proc writeInt64Line(value: int64) =
  if outputPos + 32 > OutChunk:
    flushOutput()
  var digits: array[24, char]
  var count = 0
  var rem = value
  if rem == 0'i64:
    digits[0] = '0'
    count = 1
  else:
    while rem > 0'i64:
      let nextRem = rem div 10'i64
      digits[count] = chr(ord('0') + int(rem - nextRem * 10'i64))
      inc count
      rem = nextRem
  for i in countdown(count - 1, 0):
    outputBuffer[outputPos] = digits[i]
    inc outputPos
  outputBuffer[outputPos] = '\n'
  inc outputPos

proc countFavoriteSubarrays(hairLen: int; distinctFav: int): int64 =
  if distinctFav == 0 or hairLen < distinctFav:
    return 0'i64
  var leftIdx = 0
  var covered = 0
  var totalWays = 0'i64
  for rightIdx in 0 ..< hairLen:
    let rightSlot = int(colorSlot[int(hairColors[rightIdx])])
    if rightSlot != 0:
      let prevCount = slotFreq[rightSlot]
      if prevCount == 0'i32:
        inc covered
      slotFreq[rightSlot] = prevCount + 1'i32
      while covered == distinctFav:
        let leftSlot = int(colorSlot[int(hairColors[leftIdx])])
        inc leftIdx
        if leftSlot != 0:
          let nextCount = slotFreq[leftSlot] - 1'i32
          slotFreq[leftSlot] = nextCount
          if nextCount == 0'i32:
            dec covered
    totalWays += int64(leftIdx)
  return totalWays

proc main() =
  let inputData = readBulkInput()
  var pos = 0
  var testCases = 0
  if not nextInt(inputData, pos, testCases):
    return
  for caseIdx in 0 ..< testCases:
    var hairLen = 0
    if not nextInt(inputData, pos, hairLen):
      break
    for i in 0 ..< hairLen:
      var rawColor = 0
      discard nextInt(inputData, pos, rawColor)
      hairColors[i] = int32(rawColor + ColorOffset)
    var favCount = 0
    discard nextInt(inputData, pos, favCount)
    var distinctFav = 0
    for j in 0 ..< favCount:
      var rawColor = 0
      discard nextInt(inputData, pos, rawColor)
      let shifted = rawColor + ColorOffset
      if colorSlot[shifted] == 0'i16:
        inc distinctFav
        colorSlot[shifted] = int16(distinctFav)
        favoriteSlots[distinctFav - 1] = int32(shifted)
    writeInt64Line(countFavoriteSubarrays(hairLen, distinctFav))
    for i in 0 ..< distinctFav:
      colorSlot[int(favoriteSlots[i])] = 0'i16
      slotFreq[i + 1] = 0'i32
  flushOutput()

main()
{.pop.}
