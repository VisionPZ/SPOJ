{.push checks: off.}
{.passC: "-O3".}

const
  maxN = 100005
  maxK = 21
  maxEdges = 2 * maxN
  inputBufSize = 1 shl 18
  outputBufSize = 1 shl 18
  flushMargin = 32
  firstDigitCode = 48

var
  inputBuf: array[inputBufSize, char]
  inputPos: int
  inputLen: int
  outputBuf: array[outputBufSize, char]
  outputPos: int
  head: array[maxN, int32]
  toNode: array[maxEdges, int32]
  nextEdge: array[maxEdges, int32]
  parentArr: array[maxN, int32]
  orderArr: array[maxN, int32]
  uncov: array[maxN * maxK, int32]
  spare: array[maxN * maxK, int64]
  edgeCount: int32

proc refillInput(): bool =
  inputPos = 0
  inputLen = readBuffer(stdin, addr inputBuf[0], inputBufSize)
  result = inputLen > 0

proc nextByte(ch: var char): bool =
  if inputPos >= inputLen:
    if not refillInput():
      return false
  ch = inputBuf[inputPos]
  inc inputPos
  return true

proc readNextInt(parsed: var int): bool =
  var ch = '\0'
  while true:
    if not nextByte(ch):
      return false
    if ch > ' ':
      break
  var acc = 0
  while ch >= '0' and ch <= '9':
    acc = acc * 10 + (ord(ch) - firstDigitCode)
    if not nextByte(ch):
      break
  parsed = acc
  return true

proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0

proc writeInt64Line(value: int64) =
  if outputPos + flushMargin > outputBufSize:
    flushOutput()
  if value == 0'i64:
    outputBuf[outputPos] = '0'
    inc outputPos
  else:
    var revDigits: array[24, char]
    var digitCount = 0
    var rem = value
    while rem > 0'i64:
      let quot = rem div 10'i64
      revDigits[digitCount] = char(firstDigitCode + int(rem - quot * 10'i64))
      inc digitCount
      rem = quot
    while digitCount > 0:
      dec digitCount
      outputBuf[outputPos] = revDigits[digitCount]
      inc outputPos
  outputBuf[outputPos] = '\n'
  inc outputPos

proc addEdge(u: int32; v: int32) =
  toNode[edgeCount] = v
  nextEdge[edgeCount] = head[u]
  head[u] = edgeCount
  inc edgeCount

proc main() =
  var n = 0
  if not readNextInt(n):
    return
  var s = 0
  var k = 0
  discard readNextInt(s)
  discard readNextInt(k)
  for i in 1 .. n:
    head[i] = -1'i32
  edgeCount = 0'i32
  for i in 1 ..< n:
    var u = 0
    var v = 0
    discard readNextInt(u)
    discard readNextInt(v)
    addEdge(int32(u), int32(v))
    addEdge(int32(v), int32(u))

  var qHead = 0
  var qTail = 1
  orderArr[0] = 1'i32
  parentArr[1] = 0'i32
  while qHead < qTail:
    let u = orderArr[qHead]
    inc qHead
    let p = parentArr[u]
    var e = head[u]
    while e != -1'i32:
      let v = toNode[e]
      if v != p:
        parentArr[v] = u
        orderArr[qTail] = v
        inc qTail
      e = nextEdge[e]

  let stride = k + 1
  let s64 = int64(s)
  var answer = 0'i64

  for idx in countdown(n - 1, 0):
    let u = int(orderArr[idx])
    let base = u * stride
    inc uncov[base]

    let farUncov = uncov[base + k]
    if farUncov > 0'i32:
      let need = (int64(farUncov) + s64 - 1'i64) div s64
      answer += need
      spare[base] += need * s64

    for i in 0 .. k:
      let j = k - i
      let uVal = uncov[base + i]
      if uVal > 0'i32:
        let sVal = spare[base + j]
        if sVal > 0'i64:
          var take = int64(uVal)
          if sVal < take:
            take = sVal
          uncov[base + i] = uVal - int32(take)
          spare[base + j] = sVal - take

    if idx > 0:
      for i in 0 ..< k:
        let j = k - 1 - i
        let uVal = uncov[base + i]
        if uVal > 0'i32:
          let sVal = spare[base + j]
          if sVal > 0'i64:
            var take = int64(uVal)
            if sVal < take:
              take = sVal
            uncov[base + i] = uVal - int32(take)
            spare[base + j] = sVal - take

      let pBase = int(parentArr[u]) * stride
      for d in 0 ..< k:
        uncov[pBase + d + 1] += uncov[base + d]
        spare[pBase + d + 1] += spare[base + d]
    else:
      for i in countdown(k, 0):
        var uVal = uncov[base + i]
        if uVal > 0'i32:
          for j in countdown(k - i, 0):
            let sVal = spare[base + j]
            if sVal > 0'i64:
              var take = int64(uVal)
              if sVal < take:
                take = sVal
              uVal -= int32(take)
              spare[base + j] = sVal - take
              if uVal == 0'i32:
                break
          uncov[base + i] = uVal
      var remaining = 0'i64
      for i in 0 .. k:
        remaining += int64(uncov[base + i])
      if remaining > 0'i64:
        answer += (remaining + s64 - 1'i64) div s64

  writeInt64Line(answer)
  flushOutput()

main()
