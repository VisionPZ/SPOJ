{.push checks: off.}
{.passC: "-O3".}

const
  MaxHouses = 50
  MaxPresents = 50
  InputBufSize = 1 shl 18
  OutputBufSize = 1 shl 18
  FlushMargin = 64

when declared(csize_t):
  proc cSnprintf(dest: cstring; maxLen: csize_t; fmt: cstring; value: float64): cint {.importc: "snprintf", header: "<stdio.h>".}
else:
  proc cSnprintf(dest: cstring; maxLen: csize; fmt: cstring; value: float64): cint {.importc: "snprintf", header: "<stdio.h>".}

var
  inputBuf: array[InputBufSize, char]
  inputPos: int
  inputLen: int
  outputBuf: array[OutputBufSize, char]
  outputPos: int
  males: array[MaxHouses, int]
  females: array[MaxHouses, int]
  adjMatrix: array[MaxHouses, array[MaxHouses, bool]]
  neighbors: array[MaxHouses, array[MaxHouses, int]]
  deg: array[MaxHouses, int]
  sumM: array[MaxHouses, int]
  sumF: array[MaxHouses, int]
  invDeg: array[MaxHouses, float64]
  dp: array[2, array[MaxPresents + 1, array[MaxHouses, float64]]]
  arrived: array[MaxHouses, float64]

proc refillInput(): bool =
  inputPos = 0
  inputLen = readBuffer(stdin, addr inputBuf[0], InputBufSize)
  result = inputLen > 0

proc readNextInt(parsed: var int): bool =
  var ch = '\0'
  while true:
    if inputPos >= inputLen:
      if not refillInput():
        return false
    ch = inputBuf[inputPos]
    inc inputPos
    if ch > ' ':
      break

  var sign = 1
  if ch == '-':
    sign = -1
    if inputPos >= inputLen:
      if not refillInput():
        return false
    ch = inputBuf[inputPos]
    inc inputPos
  elif ch == '+':
    if inputPos >= inputLen:
      if not refillInput():
        return false
    ch = inputBuf[inputPos]
    inc inputPos

  var acc = 0
  while ch >= '0' and ch <= '9':
    acc = acc * 10 + (ord(ch) - ord('0'))
    if inputPos >= inputLen:
      if not refillInput():
        break
    ch = inputBuf[inputPos]
    inc inputPos

  parsed = sign * acc
  result = true

proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0

proc appendProb(value: float64) =
  if outputPos + FlushMargin >= OutputBufSize:
    flushOutput()
  var clamped = value
  if clamped < 0.0:
    clamped = 0.0
  elif clamped > 1.0:
    clamped = 1.0
  when declared(csize_t):
    let written = cSnprintf(cast[cstring](addr outputBuf[outputPos]), csize_t(32), "%.6f", clamped)
  else:
    let written = cSnprintf(cast[cstring](addr outputBuf[outputPos]), csize(32), "%.6f", clamped)
  if written > 0:
    outputPos += int(written)
  outputBuf[outputPos] = '\n'
  inc outputPos

proc solve() =
  var houseCount = 0
  var roadCount = 0
  if not readNextInt(houseCount):
    return
  if not readNextInt(roadCount):
    return

  for idx in 0 ..< houseCount:
    var mVal = 0
    var fVal = 0
    discard readNextInt(mVal)
    discard readNextInt(fVal)
    males[idx] = mVal
    females[idx] = fVal

  for idx in 0 ..< roadCount:
    var aNode = 0
    var bNode = 0
    discard readNextInt(aNode)
    discard readNextInt(bNode)
    dec aNode
    dec bNode
    if aNode >= 0 and aNode < houseCount and bNode >= 0 and bNode < houseCount and aNode != bNode:
      adjMatrix[aNode][bNode] = true
      adjMatrix[bNode][aNode] = true

  var maleGifts = 0
  var femaleGifts = 0
  discard readNextInt(maleGifts)
  discard readNextInt(femaleGifts)

  for u in 0 ..< houseCount:
    var d = 0
    var sm = 0
    var sf = 0
    for v in 0 ..< houseCount:
      if adjMatrix[u][v]:
        neighbors[u][d] = v
        inc d
        sm += males[v]
        sf += females[v]
    deg[u] = d
    sumM[u] = sm
    sumF[u] = sf
    if d > 0:
      invDeg[u] = 1.0 / float64(d)
    else:
      invDeg[u] = 0.0

  var curLayer = 0
  dp[curLayer][maleGifts][0] = 1.0

  let totalStart = maleGifts + femaleGifts
  for totalLeft in countdown(totalStart, 1):
    let nxtLayer = 1 - curLayer
    let nextLeft = totalLeft - 1
    var nextMinM = nextLeft - femaleGifts
    if nextMinM < 0:
      nextMinM = 0
    var nextMaxM = maleGifts
    if nextLeft < nextMaxM:
      nextMaxM = nextLeft

    for m in nextMinM .. nextMaxM:
      for u in 0 ..< houseCount:
        dp[nxtLayer][m][u] = 0.0

    var curMinM = totalLeft - femaleGifts
    if curMinM < 0:
      curMinM = 0
    var curMaxM = maleGifts
    if totalLeft < curMaxM:
      curMaxM = totalLeft

    let denomTotal = float64(totalLeft)
    for m in curMinM .. curMaxM:
      let f = totalLeft - m
      for u in 0 ..< houseCount:
        arrived[u] = 0.0

      for u in 0 ..< houseCount:
        let prob = dp[curLayer][m][u]
        if prob == 0.0:
          continue
        let d = deg[u]
        if d == 0:
          continue
        let totalWeight = sumM[u] * m + sumF[u] * f
        if totalWeight == 0:
          let share = prob * invDeg[u]
          for idx in 0 ..< d:
            let v = neighbors[u][idx]
            arrived[v] += share
        else:
          let scale = prob / float64(totalWeight)
          for idx in 0 ..< d:
            let v = neighbors[u][idx]
            let w = males[v] * m + females[v] * f
            if w > 0:
              arrived[v] += scale * float64(w)

      if m > 0:
        let pMale = float64(m) / denomTotal
        for v in 0 ..< houseCount:
          dp[nxtLayer][m - 1][v] += arrived[v] * pMale
      if f > 0:
        let pFemale = float64(f) / denomTotal
        for v in 0 ..< houseCount:
          dp[nxtLayer][m][v] += arrived[v] * pFemale

    curLayer = nxtLayer

  for u in 0 ..< houseCount:
    appendProb(dp[curLayer][0][u])
  flushOutput()

solve()
