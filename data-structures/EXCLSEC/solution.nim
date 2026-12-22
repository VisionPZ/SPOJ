{.push checks: off.}
{.passC: "-O3".}

const
  readChunkSize = 1 shl 18
  flushThreshold = 1 shl 18
  stampMask = 0xFFFFFFFF00000000'u64

var
  readBuf: array[readChunkSize, char]
  readPos = 0
  readLen = 0
  outputBuffer = newStringOfCap(flushThreshold + 64)
  prefixXor: seq[uint32]
  hashTable: seq[uint64]
  tableMask: uint32 = 0'u32
  curStamp: uint32 = 0'u32
  curStampShift: uint64 = 0'u64
  hashSalt: uint32 = 0'u32

proc readUint32(value: var uint32): bool =
  var ch: char
  while true:
    if readPos >= readLen:
      readPos = 0
      readLen = stdin.readBuffer(addr readBuf[0], readChunkSize)
      if readLen == 0:
        return false
    ch = readBuf[readPos]
    readPos += 1
    if ord(ch) > 32:
      break
  var acc = uint32(ord(ch) - 48)
  while true:
    if readPos >= readLen:
      readPos = 0
      readLen = stdin.readBuffer(addr readBuf[0], readChunkSize)
      if readLen == 0:
        value = acc
        return true
    ch = readBuf[readPos]
    let digit = ord(ch) - 48
    if digit < 0 or digit > 9:
      break
    readPos += 1
    acc = acc * 10'u32 + uint32(digit)
  value = acc
  return true

proc flushOutput() =
  if outputBuffer.len > 0:
    discard stdout.writeBuffer(addr outputBuffer[0], outputBuffer.len)
    outputBuffer.setLen(0)

proc appendAnswer(allowed: bool) =
  if allowed:
    outputBuffer.add('Y')
  else:
    outputBuffer.add('N')
  outputBuffer.add('\n')
  if outputBuffer.len >= flushThreshold:
    flushOutput()

proc appendSeparator() =
  outputBuffer.add('-')
  outputBuffer.add('\n')
  if outputBuffer.len >= flushThreshold:
    flushOutput()

proc mixKey(key, salt: uint32): uint32 {.inline.} =
  var h = key xor salt
  h = h xor (h shr 16)
  h = h * 0x7feb352d'u32
  h = h xor (h shr 15)
  h = h * 0x846ca68b'u32
  h = h xor (h shr 16)
  return h

proc prepareTable(itemCount: int) =
  var targetCap = 16
  let minCap = itemCount * 2 + 16
  while targetCap < minCap:
    targetCap = targetCap shl 1
  if hashTable.len < targetCap:
    hashTable.setLen(targetCap)
    curStamp = 1'u32
    for idx in 0 ..< targetCap:
      hashTable[idx] = 0'u64
  else:
    curStamp += 1'u32
    if curStamp == 0'u32:
      curStamp = 1'u32
      for idx in 0 ..< hashTable.len:
        hashTable[idx] = 0'u64
  tableMask = uint32(targetCap - 1)
  curStampShift = uint64(curStamp) shl 32

proc insertKey(key: uint32) {.inline.} =
  let target = curStampShift or uint64(key)
  var idx = int(mixKey(key, hashSalt) and tableMask)
  let maskInt = int(tableMask)
  while true:
    let slot = hashTable[idx]
    if slot == target:
      return
    if (slot and stampMask) != curStampShift:
      hashTable[idx] = target
      return
    idx = (idx + 1) and maskInt

proc hasKey(key: uint32): bool {.inline.} =
  let target = curStampShift or uint64(key)
  var idx = int(mixKey(key, hashSalt) and tableMask)
  let maskInt = int(tableMask)
  while true:
    let slot = hashTable[idx]
    if slot == target:
      return true
    if (slot and stampMask) != curStampShift:
      return false
    idx = (idx + 1) and maskInt

proc solve() =
  var rawN: uint32 = 0'u32
  var rawT: uint32 = 0'u32
  var rawQ: uint32 = 0'u32
  while readUint32(rawN) and readUint32(rawT) and readUint32(rawQ):
    if rawN == 0'u32 and rawT == 0'u32 and rawQ == 0'u32:
      break
    let employeeCount = int(rawN)
    let teamCount = int(rawT)
    let queryCount = int(rawQ)
    if prefixXor.len <= employeeCount:
      prefixXor.setLen(employeeCount + 1)
    prefixXor[0] = 0'u32
    var empId: uint32 = 0'u32
    for idx in 1 .. employeeCount:
      if not readUint32(empId):
        empId = 0'u32
      prefixXor[idx] = prefixXor[idx - 1] xor empId
    hashSalt = (rawN * 0x9e3779b1'u32) xor
               (rawT * 0x85ebca77'u32) xor
               (rawQ * 0xc2b2ae3d'u32) xor
               prefixXor[employeeCount] xor
               prefixXor[employeeCount shr 1] xor
               0x27d4eb2f'u32
    prepareTable(employeeCount + teamCount)
    for idx in 1 .. employeeCount:
      insertKey(prefixXor[idx] xor prefixXor[idx - 1])
    var leftVal: uint32 = 0'u32
    var rightVal: uint32 = 0'u32
    for idx in 0 ..< teamCount:
      if not (readUint32(leftVal) and readUint32(rightVal)):
        break
      let teamXor = prefixXor[int(rightVal)] xor prefixXor[int(leftVal) - 1]
      insertKey(teamXor)
    var queryVal: uint32 = 0'u32
    for idx in 0 ..< queryCount:
      if not readUint32(queryVal):
        break
      appendAnswer(not hasKey(queryVal))
    appendSeparator()
  flushOutput()

solve()
