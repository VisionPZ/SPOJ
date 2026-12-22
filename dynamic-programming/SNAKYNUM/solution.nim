{.push checks: off.}
{.passC: "-O3".}

const
  InChunk = 1 shl 16
  OutChunk = 1 shl 18

type
  Mat9 = array[9, array[9, uint64]]

var
  outBuf = newString(OutChunk)
  outPos = 0

proc mulMat(a, b: Mat9; modVal: uint64): Mat9 =
  for i in 0 .. 8:
    for j in 0 .. 8:
      var acc = 0'u64
      for k in 0 .. 8:
        acc += a[i][k] * b[k][j]
      result[i][j] = acc mod modVal

proc mulByP(a: Mat9; modVal: uint64): Mat9 =
  for j in 0 .. 8:
    var acc = 0'u64
    for i in 0 .. 8:
      acc += a[8 - i][j]
      if acc >= modVal:
        acc -= modVal
      result[i][j] = acc

proc addMat(a: var Mat9; b: Mat9; modVal: uint64) =
  for i in 0 .. 8:
    for j in 0 .. 8:
      var val = a[i][j] + b[i][j]
      if val >= modVal:
        val -= modVal
      a[i][j] = val

proc solveSnaky(n, modVal: uint64): uint64 =
  if n == 1'u64:
    return 10'u64 mod modVal
  let steps = n - 1'u64
  var highestBit = 0
  var temp = steps
  while temp > 1'u64:
    temp = temp shr 1
    inc highestBit
  var powMat: Mat9
  var sumMat: Mat9
  for i in 0 .. 8:
    powMat[i][i] = 1'u64
  for bit in countdown(highestBit, 0):
    var prod = mulMat(powMat, sumMat, modVal)
    addMat(sumMat, prod, modVal)
    powMat = mulMat(powMat, powMat, modVal)
    if ((steps shr bit) and 1'u64) != 0'u64:
      addMat(sumMat, powMat, modVal)
      powMat = mulByP(powMat, modVal)
  var total = 10'u64 mod modVal
  for j in 0 .. 8:
    var colSum = 0'u64
    for i in 0 .. 8:
      colSum += sumMat[i][j]
      if colSum >= modVal:
        colSum -= modVal
    let initWeight = uint64(2 * j + 1) mod modVal
    total = (total + colSum * initWeight) mod modVal
  return total

proc loadInput(): string =
  var data = newString(InChunk)
  var totalLen = 0
  while true:
    if totalLen + InChunk > data.len:
      data.setLen(data.len * 2)
    let got = stdin.readBuffer(addr data[totalLen], InChunk)
    if got <= 0:
      break
    totalLen += got
  data.setLen(totalLen)
  return data

proc nextUint(buf: string; pos: var int; value: var uint64): bool =
  let totalLen = buf.len
  while pos < totalLen and buf[pos] <= ' ':
    inc pos
  if pos >= totalLen:
    return false
  var acc = 0'u64
  while pos < totalLen and buf[pos] >= '0' and buf[pos] <= '9':
    acc = acc * 10'u64 + uint64(ord(buf[pos]) - ord('0'))
    inc pos
  value = acc
  return true

proc flushOut() =
  if outPos > 0:
    discard stdout.writeBuffer(addr outBuf[0], outPos)
    outPos = 0

proc writeUintLine(val: uint64) =
  if outPos + 32 > OutChunk:
    flushOut()
  var digits: array[24, char]
  var count = 0
  var rem = val
  if rem == 0'u64:
    digits[0] = '0'
    count = 1
  else:
    while rem > 0'u64:
      let nextRem = rem div 10'u64
      digits[count] = chr(ord('0') + int(rem - nextRem * 10'u64))
      inc count
      rem = nextRem
  for i in countdown(count - 1, 0):
    outBuf[outPos] = digits[i]
    inc outPos
  outBuf[outPos] = '\n'
  inc outPos

proc main() =
  let inputData = loadInput()
  var pos = 0
  var testCount = 0'u64
  if not nextUint(inputData, pos, testCount):
    return
  var i = 0'u64
  while i < testCount:
    var n = 0'u64
    var modVal = 0'u64
    if not nextUint(inputData, pos, n):
      break
    if not nextUint(inputData, pos, modVal):
      break
    writeUintLine(solveSnaky(n, modVal))
    inc i
  flushOut()

main()
{.pop.}
