{.push checks: off.}
{.passC: "-O3".}

const
  ModVal = 1_000_000_007'u64
  StateCount = 6
  BufCap = 1 shl 18

type
  StateVec = array[StateCount, uint64]
  TransMat = array[StateCount, array[StateCount, uint64]]

var
  inBuf: array[BufCap, char]
  inPos: int = 0
  inLen: int = 0
  outBuf: array[BufCap, char]
  outPos: int = 0
  digitBuf: array[24, char]

proc refillInput(): bool =
  inPos = 0
  inLen = stdin.readBuffer(addr inBuf[0], BufCap)
  return inLen > 0

proc nextByte(ch: var char): bool =
  if inPos >= inLen:
    if not refillInput():
      return false
  ch = inBuf[inPos]
  inc inPos
  return true

proc readUInt64(val: var uint64): bool =
  var ch: char
  while true:
    if not nextByte(ch):
      return false
    if ch >= '0' and ch <= '9':
      break
  var acc: uint64 = uint64(ord(ch) - ord('0'))
  while true:
    if not nextByte(ch):
      break
    if ch < '0' or ch > '9':
      break
    acc = acc * 10'u64 + uint64(ord(ch) - ord('0'))
  val = acc
  return true

proc flushOutput() =
  if outPos > 0:
    var written = 0
    while written < outPos:
      let sent = stdout.writeBuffer(addr outBuf[written], outPos - written)
      if sent <= 0:
        break
      written += sent
    outPos = 0

proc writeUInt64Line(x: uint64) =
  if outPos > BufCap - 32:
    flushOutput()
  var v = x
  var idx = 0
  if v == 0'u64:
    digitBuf[0] = '0'
    idx = 1
  else:
    while v > 0'u64:
      digitBuf[idx] = char(ord('0') + int(v mod 10'u64))
      v = v div 10'u64
      inc idx
  while idx > 0:
    dec idx
    outBuf[outPos] = digitBuf[idx]
    inc outPos
  outBuf[outPos] = '\n'
  inc outPos

proc mulVecMat(vec: StateVec, mat: TransMat): StateVec =
  var nextVec: StateVec
  for col in 0 ..< StateCount:
    var acc: uint64 = 0'u64
    for row in 0 ..< StateCount:
      acc += vec[row] * mat[row][col]
    nextVec[col] = acc mod ModVal
  return nextVec

proc mulMatMat(left: TransMat, right: TransMat): TransMat =
  var prod: TransMat
  for row in 0 ..< StateCount:
    for col in 0 ..< StateCount:
      var acc: uint64 = 0'u64
      for mid in 0 ..< StateCount:
        acc += left[row][mid] * right[mid][col]
      prod[row][col] = acc mod ModVal
  return prod

proc solveCase(cols: uint64, colors: uint64): uint64 =
  if cols == 0'u64:
    return 0'u64
  if colors == 1'u64:
    if cols <= 2'u64:
      return 1'u64
    return 0'u64

  let km = colors mod ModVal
  let a1 = (km + ModVal - 1'u64) mod ModVal
  let a2 = (km + ModVal - 2'u64) mod ModVal
  let a1a2 = (a1 * a2) mod ModVal
  let kSq = (km * km) mod ModVal
  let threeK = (3'u64 * km) mod ModVal
  let d2 = (kSq + ModVal - threeK + 3'u64) mod ModVal
  let kA1 = (km * a1) mod ModVal

  var state: StateVec
  state[0] = km
  state[1] = kA1
  state[2] = (2'u64 * km) mod ModVal
  state[3] = (2'u64 * kA1) mod ModVal
  state[4] = (km + 2'u64 * kA1) mod ModVal
  state[5] = kA1

  var base: TransMat
  base[0][0] = a1
  base[0][1] = a1a2
  base[0][2] = (2'u64 * a1) mod ModVal
  base[0][3] = (2'u64 * a1a2) mod ModVal
  base[0][4] = (a1 + 2'u64 * a1a2) mod ModVal
  base[0][5] = a1a2

  base[1][0] = a2
  base[1][1] = d2
  base[1][2] = (2'u64 * a2) mod ModVal
  base[1][3] = (2'u64 * d2) mod ModVal
  base[1][4] = (a2 + 2'u64 * d2) mod ModVal
  base[1][5] = d2

  base[2][1] = a1
  base[2][3] = a1
  base[2][4] = a1

  base[3][1] = a2
  base[3][3] = a2
  base[3][4] = a2

  base[4][0] = 1'u64
  base[5][1] = 1'u64

  var exp = cols - 1'u64
  while exp > 0'u64:
    if (exp and 1'u64) != 0'u64:
      state = mulVecMat(state, base)
    exp = exp shr 1
    if exp > 0'u64:
      base = mulMatMat(base, base)

  return (state[0] + state[1]) mod ModVal

proc main() =
  var testCount: uint64
  if not readUInt64(testCount):
    return
  var i: uint64 = 0'u64
  while i < testCount:
    var cols, colors: uint64
    if not readUInt64(cols):
      break
    if not readUInt64(colors):
      break
    writeUInt64Line(solveCase(cols, colors))
    inc i
  flushOutput()

main()
