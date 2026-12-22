{.push checks: off.}
{.passC: "-O3".}

const
  readChunkBytes = 1 shl 18
  flushBlockBytes = 1 shl 18
  spaceByte = 32'u8
  minusByte = 45'u8
  zeroDigitByte = 48'u8
  nineDigitByte = 57'u8
  newlineByte = 10'u8
  radixBits = 11
  radixBuckets = 1 shl radixBits
  radixMask = uint64(radixBuckets - 1)
  typeGreater = 1
  typeLess = 2
  typeEqual = 3
  typeNotEqual = 4

type
  OutputWriter = object
    buffer: string
    length: int

proc initOutputWriter(): OutputWriter =
  result.buffer = newString(flushBlockBytes)
  result.length = 0

proc flushOutput(writer: var OutputWriter) =
  if writer.length > 0:
    discard stdout.writeBuffer(addr writer.buffer[0], writer.length)
    writer.length = 0

proc writeByte(writer: var OutputWriter, value: uint8) =
  if writer.length == flushBlockBytes:
    flushOutput(writer)
  writer.buffer[writer.length] = char(value)
  inc writer.length

proc writeInt64(writer: var OutputWriter, value: int64) =
  if writer.length + 24 > flushBlockBytes:
    flushOutput(writer)
  if value == 0'i64:
    writer.buffer[writer.length] = '0'
    inc writer.length
    return
  var digits: array[24, char]
  var digitCount = 0
  var remaining = value
  if remaining < 0'i64:
    writer.buffer[writer.length] = '-'
    inc writer.length
    remaining = -remaining
  while remaining > 0'i64:
    let nextValue = remaining div 10'i64
    digits[digitCount] = char(uint8(remaining - nextValue * 10'i64) + zeroDigitByte)
    inc digitCount
    remaining = nextValue
  while digitCount > 0:
    dec digitCount
    writer.buffer[writer.length] = digits[digitCount]
    inc writer.length

proc readAllInput(): string =
  var capacity = readChunkBytes
  var totalBytes = 0
  result = newString(capacity)
  while true:
    let available = capacity - totalBytes
    let gotBytes = stdin.readBuffer(addr result[totalBytes], available)
    if gotBytes <= 0:
      break
    totalBytes += gotBytes
    if totalBytes == capacity:
      capacity = capacity shl 1
      result.setLen(capacity)
  result.setLen(totalBytes)

proc readInt64(inputData: string, scanPos: var int): int64 =
  let totalLen = inputData.len
  while scanPos < totalLen and uint8(inputData[scanPos]) <= spaceByte:
    inc scanPos
  var negative = false
  if scanPos < totalLen and uint8(inputData[scanPos]) == minusByte:
    negative = true
    inc scanPos
  var value = 0'i64
  while scanPos < totalLen:
    let digitByte = uint8(inputData[scanPos])
    if digitByte < zeroDigitByte or digitByte > nineDigitByte:
      break
    value = value * 10'i64 + int64(digitByte - zeroDigitByte)
    inc scanPos
  if negative:
    return -value
  return value

proc sortEvents(events: var seq[uint64], eventCount: int, maxEvent: uint64) =
  if eventCount <= 1:
    return
  var scratch = newSeq[uint64](eventCount)
  var counts = newSeq[int](radixBuckets)
  var shift = 0
  while shift < 64 and (maxEvent shr shift) != 0'u64:
    zeroMem(addr counts[0], radixBuckets * sizeof(int))
    for i in 0 ..< eventCount:
      let bucket = int((events[i] shr shift) and radixMask)
      inc counts[bucket]
    var prefix = 0
    for bucket in 0 ..< radixBuckets:
      let bucketCount = counts[bucket]
      counts[bucket] = prefix
      prefix += bucketCount
    for i in 0 ..< eventCount:
      let packedEvent = events[i]
      let bucket = int((packedEvent shr shift) and radixMask)
      scratch[counts[bucket]] = packedEvent
      inc counts[bucket]
    swap(events, scratch)
    shift += radixBits

proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  let inequalityCount = int(readInt64(inputData, scanPos))
  var events = newSeq[uint64](inequalityCount * 2)
  var eventCount = 0
  var maxEvent = 0'u64
  var baseCount = 0

  for i in 0 ..< inequalityCount:
    let kind = int(readInt64(inputData, scanPos))
    let rhsValue = readInt64(inputData, scanPos)
    if kind == typeGreater:
      if rhsValue < 0'i64:
        inc baseCount
      else:
        let packed = (uint64(rhsValue + 1'i64) shl 1) or 1'u64
        events[eventCount] = packed
        if packed > maxEvent:
          maxEvent = packed
        inc eventCount
    elif kind == typeLess:
      if rhsValue > 0'i64:
        inc baseCount
        let packed = uint64(rhsValue) shl 1
        events[eventCount] = packed
        if packed > maxEvent:
          maxEvent = packed
        inc eventCount
    elif kind == typeEqual:
      if rhsValue == 0'i64:
        inc baseCount
        let packed = 1'u64 shl 1
        events[eventCount] = packed
        if packed > maxEvent:
          maxEvent = packed
        inc eventCount
      elif rhsValue > 0'i64:
        let enterEvent = (uint64(rhsValue) shl 1) or 1'u64
        let exitEvent = uint64(rhsValue + 1'i64) shl 1
        events[eventCount] = enterEvent
        inc eventCount
        events[eventCount] = exitEvent
        if exitEvent > maxEvent:
          maxEvent = exitEvent
        inc eventCount
    elif kind == typeNotEqual:
      if rhsValue < 0'i64:
        inc baseCount
      elif rhsValue == 0'i64:
        let packed = (1'u64 shl 1) or 1'u64
        events[eventCount] = packed
        if packed > maxEvent:
          maxEvent = packed
        inc eventCount
      else:
        inc baseCount
        let leaveEvent = uint64(rhsValue) shl 1
        let rejoinEvent = (uint64(rhsValue + 1'i64) shl 1) or 1'u64
        events[eventCount] = leaveEvent
        inc eventCount
        events[eventCount] = rejoinEvent
        if rejoinEvent > maxEvent:
          maxEvent = rejoinEvent
        inc eventCount

  sortEvents(events, eventCount, maxEvent)

  var currentCount = baseCount
  var bestCount = baseCount
  var bestValue = 0'i64
  var eventIndex = 0
  while eventIndex < eventCount:
    let position = int64(events[eventIndex] shr 1)
    while eventIndex < eventCount and int64(events[eventIndex] shr 1) == position:
      if (events[eventIndex] and 1'u64) != 0'u64:
        inc currentCount
      else:
        dec currentCount
      inc eventIndex
    if currentCount > bestCount:
      bestCount = currentCount
      bestValue = position

  var writer = initOutputWriter()
  writeInt64(writer, int64(bestCount))
  writeByte(writer, spaceByte)
  writeInt64(writer, bestValue)
  writeByte(writer, newlineByte)
  flushOutput(writer)

main()
