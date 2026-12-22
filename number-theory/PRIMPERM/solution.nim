{.push checks: off.}
{.passC: "-O3".}

const
  MaxValue = 10_000_000
  HalfCount = MaxValue div 2
  HalfWords = HalfCount div 64
  ChunkSize = 10_000
  TableSize = 1 shl 16
  TableMask = TableSize - 1
  InBufSize = 1 shl 16
  OutBufSize = 1 shl 18

proc ctzll(value: uint64): cint {.importc: "__builtin_ctzll", nodecl.}

var
  isComposite: array[HalfWords, uint64]
  packNoPad: array[ChunkSize, uint32]
  packPad4: array[ChunkSize, uint32]
  tableKeys: array[TableSize, uint32]
  tableVals: array[TableSize, uint16]
  inBuf: array[InBufSize, char]
  inPos: int
  inLen: int
  outBuf: array[OutBufSize, char]
  outPos: int

proc buildTables() =
  for x in 1 ..< ChunkSize:
    if x < 10:
      packNoPad[x] = 1'u32 shl (x * 3)
    else:
      packNoPad[x] = packNoPad[x div 10] + (1'u32 shl ((x mod 10) * 3))
  for x in 0 ..< ChunkSize:
    let d3 = x div 1000
    let d2 = (x div 100) mod 10
    let d1 = (x div 10) mod 10
    let d0 = x mod 10
    packPad4[x] =
      (1'u32 shl (d3 * 3)) +
      (1'u32 shl (d2 * 3)) +
      (1'u32 shl (d1 * 3)) +
      (1'u32 shl (d0 * 3))

proc hashKey(key: uint32): int {.inline.} =
  var mixed = key * 2654435761'u32
  mixed = mixed xor (mixed shr 16)
  result = int(mixed and uint32(TableMask))

proc recordKey(key: uint32) {.inline.} =
  var slot = hashKey(key)
  while true:
    let existing = tableKeys[slot]
    if existing == key:
      tableVals[slot] = tableVals[slot] + 1'u16
      return
    if existing == 0'u32:
      tableKeys[slot] = key
      tableVals[slot] = 1'u16
      return
    slot = (slot + 1) and TableMask

proc lookupKey(key: uint32): int {.inline.} =
  var slot = hashKey(key)
  while true:
    let existing = tableKeys[slot]
    if existing == key:
      return int(tableVals[slot])
    if existing == 0'u32:
      return 0
    slot = (slot + 1) and TableMask

proc buildSieveAndCounts() =
  isComposite[0] = 1'u64
  var idx = 1
  while true:
    let candidate = (idx shl 1) + 1
    if candidate * candidate >= MaxValue:
      break
    if (isComposite[idx shr 6] and (1'u64 shl (idx and 63))) == 0'u64:
      var mark = (candidate * candidate) shr 1
      while mark < HalfCount:
        let wordIdx = mark shr 6
        isComposite[wordIdx] = isComposite[wordIdx] or (1'u64 shl (mark and 63))
        mark += candidate
    idx += 1

  recordKey(packNoPad[2])
  var blockBase = 0
  var nextBlock = ChunkSize
  var currentHi = 0
  var hiPack = 0'u32

  for wordIdx in 0 ..< HalfWords:
    var primeMask = not isComposite[wordIdx]
    let wordBase = (wordIdx shl 7) + 1
    while primeMask != 0'u64:
      let bit = int(ctzll(primeMask))
      primeMask = primeMask and (primeMask - 1'u64)
      let primeVal = wordBase + (bit shl 1)
      if primeVal >= nextBlock:
        while primeVal >= nextBlock:
          blockBase = nextBlock
          nextBlock += ChunkSize
          currentHi += 1
          hiPack = packNoPad[currentHi]
      let key =
        if currentHi == 0: packNoPad[primeVal]
        else: hiPack + packPad4[primeVal - blockBase]
      recordKey(key)

proc nextByte(): int {.inline.} =
  if inPos >= inLen:
    inLen = stdin.readBuffer(addr inBuf[0], InBufSize)
    inPos = 0
    if inLen == 0:
      return -1
  result = ord(inBuf[inPos])
  inPos += 1

proc readInt(): int =
  var ch = nextByte()
  while ch >= 0 and ch <= 32:
    ch = nextByte()
  if ch < 0:
    return -1
  var value = 0
  while ch >= ord('0') and ch <= ord('9'):
    value = value * 10 + (ch - ord('0'))
    ch = nextByte()
  result = value

proc flushOutput() {.inline.} =
  if outPos > 0:
    discard stdout.writeBuffer(addr outBuf[0], outPos)
    outPos = 0

proc writeLineInt(value: int) {.inline.} =
  if outPos + 16 > OutBufSize:
    flushOutput()
  var digits: array[16, char]
  var count = 0
  var current = value
  if current == 0:
    digits[0] = '0'
    count = 1
  else:
    while current > 0:
      digits[count] = chr(ord('0') + (current mod 10))
      current = current div 10
      count += 1
  while count > 0:
    count -= 1
    outBuf[outPos] = digits[count]
    outPos += 1
  outBuf[outPos] = '\n'
  outPos += 1

proc packValue(value: int): uint32 {.inline.} =
  if value < ChunkSize:
    return packNoPad[value]
  result = packNoPad[value div ChunkSize] + packPad4[value mod ChunkSize]

proc main() =
  buildTables()
  buildSieveAndCounts()
  let testCount = readInt()
  if testCount <= 0:
    return
  for _ in 0 ..< testCount:
    let value = readInt()
    if value < 0:
      break
    writeLineInt(lookupKey(packValue(value)))
  flushOutput()

main()
