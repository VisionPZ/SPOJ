{.push checks: off.}
{.passC: "-O3".}

const
  ReadChunk = 1 shl 16
  WriteChunk = 1 shl 18
  MaxStates = 24
  MaxQueue = MaxStates * MaxStates
  Debruijn32 = [
    0, 1, 28, 2, 29, 14, 24, 3, 30, 22, 20, 15, 25, 17, 4, 8,
    31, 27, 13, 23, 21, 19, 16, 7, 26, 12, 18, 6, 11, 5, 10, 9
  ]

type
  Nfa = object
    stateCount: int
    adjA: array[MaxStates, uint32]
    adjB: array[MaxStates, uint32]
    acceptMask: uint32

  ExprInfo = object
    nullable: bool
    firstMask: uint32
    lastMask: uint32

var
  inputBuf: string
  inputLen = 0
  inputPos = 0
  outputBuf = newStringOfCap(WriteChunk)
  exprFirst = newStringOfCap(64)
  exprSecond = newStringOfCap(64)

proc loadAllInput() =
  var capacity = ReadChunk
  inputBuf = newString(capacity)
  inputLen = 0
  while true:
    if inputLen + ReadChunk > capacity:
      capacity = capacity * 2
      inputBuf.setLen(capacity)
    let got = stdin.readBuffer(addr inputBuf[inputLen], ReadChunk)
    if got <= 0:
      break
    inputLen += got
  inputBuf.setLen(inputLen)

proc skipSpaces() {.inline.} =
  while inputPos < inputLen and inputBuf[inputPos] <= ' ':
    inputPos += 1

proc readInt(): int =
  skipSpaces()
  var neg = false
  if inputPos < inputLen and inputBuf[inputPos] == '-':
    neg = true
    inputPos += 1
  var value = 0
  while inputPos < inputLen:
    let ch = inputBuf[inputPos]
    if ch < '0' or ch > '9':
      break
    value = value * 10 + (ord(ch) - ord('0'))
    inputPos += 1
  if neg:
    result = -value
  else:
    result = value

proc readToken(dest: var string) =
  skipSpaces()
  dest.setLen(0)
  while inputPos < inputLen and inputBuf[inputPos] > ' ':
    dest.add(inputBuf[inputPos])
    inputPos += 1

proc flushOutput() =
  if outputBuf.len > 0:
    discard stdout.writeBuffer(addr outputBuf[0], outputBuf.len)
    outputBuf.setLen(0)

proc writeIntLine(val: int) =
  if outputBuf.len + 32 >= WriteChunk:
    flushOutput()
  var num = val
  if num == 0:
    outputBuf.add('0')
    outputBuf.add('\n')
    return
  var digits: array[24, char]
  var count = 0
  if num < 0:
    outputBuf.add('-')
    num = -num
  while num > 0:
    let nextNum = num div 10
    digits[count] = char(ord('0') + (num - nextNum * 10))
    num = nextNum
    count += 1
  while count > 0:
    count -= 1
    outputBuf.add(digits[count])
  outputBuf.add('\n')

proc lowBitIndex(val: uint32): int {.inline.} =
  let isolated = val and (0'u32 - val)
  result = Debruijn32[int((isolated * 0x077CB531'u32) shr 27)]

proc parseExpr(expr: string, pos: var int, leafCount: var int,
               posA: var uint32, posB: var uint32,
               follow: var array[MaxStates, uint32]): ExprInfo =
  let ch = expr[pos]
  pos += 1
  if ch == 'a' or ch == 'b':
    leafCount += 1
    let bit = 1'u32 shl leafCount
    if ch == 'a':
      posA = posA or bit
    else:
      posB = posB or bit
    result.nullable = false
    result.firstMask = bit
    result.lastMask = bit
    return
  let left = parseExpr(expr, pos, leafCount, posA, posB, follow)
  let op = expr[pos]
  if op == '*':
    pos += 2
    var rem = left.lastMask
    while rem != 0'u32:
      let idx = lowBitIndex(rem)
      rem = rem and (rem - 1'u32)
      follow[idx] = follow[idx] or left.firstMask
    result.nullable = true
    result.firstMask = left.firstMask
    result.lastMask = left.lastMask
  elif op == '|':
    pos += 1
    let right = parseExpr(expr, pos, leafCount, posA, posB, follow)
    pos += 1
    result.nullable = left.nullable or right.nullable
    result.firstMask = left.firstMask or right.firstMask
    result.lastMask = left.lastMask or right.lastMask
  else:
    let right = parseExpr(expr, pos, leafCount, posA, posB, follow)
    pos += 1
    var rem = left.lastMask
    while rem != 0'u32:
      let idx = lowBitIndex(rem)
      rem = rem and (rem - 1'u32)
      follow[idx] = follow[idx] or right.firstMask
    result.nullable = left.nullable and right.nullable
    result.firstMask = left.firstMask
    if left.nullable:
      result.firstMask = result.firstMask or right.firstMask
    result.lastMask = right.lastMask
    if right.nullable:
      result.lastMask = result.lastMask or left.lastMask

proc buildNfa(expr: string, nfa: var Nfa) =
  var follow: array[MaxStates, uint32]
  var posA = 0'u32
  var posB = 0'u32
  var leafCount = 0
  var pos = 0
  let root = parseExpr(expr, pos, leafCount, posA, posB, follow)
  nfa.stateCount = leafCount + 1
  follow[0] = root.firstMask
  nfa.acceptMask = root.lastMask
  if root.nullable:
    nfa.acceptMask = nfa.acceptMask or 1'u32
  for i in 0 .. leafCount:
    nfa.adjA[i] = follow[i] and posA
    nfa.adjB[i] = follow[i] and posB

proc solvePair(nfa1: Nfa, nfa2: Nfa): int =
  let accept1 = nfa1.acceptMask
  let accept2 = nfa2.acceptMask
  if (accept1 and 1'u32) != 0'u32 and (accept2 and 1'u32) != 0'u32:
    return 0
  let count1 = nfa1.stateCount
  var adj1Any: array[MaxStates, uint32]
  for i in 0 ..< count1:
    adj1Any[i] = nfa1.adjA[i] or nfa1.adjB[i]
  var visited: array[MaxStates, uint32]
  var curLayer: array[MaxStates, uint32]
  var nextLayer: array[MaxStates, uint32]
  var queueU: array[MaxQueue, int]
  var queueV: array[MaxQueue, int]
  visited[0] = 1'u32
  curLayer[0] = 1'u32
  var dist = 0
  while true:
    var head = 0
    var tail = 0
    for i in 0 ..< count1:
      var rem = curLayer[i]
      while rem != 0'u32:
        let vIdx = lowBitIndex(rem)
        rem = rem and (rem - 1'u32)
        queueU[tail] = i
        queueV[tail] = vIdx
        tail += 1
    while head < tail:
      let curU = queueU[head]
      let curV = queueV[head]
      head += 1
      let mask2a = nfa2.adjA[curV]
      if mask2a != 0'u32:
        var mask1a = nfa1.adjA[curU]
        while mask1a != 0'u32:
          let nextU = lowBitIndex(mask1a)
          mask1a = mask1a and (mask1a - 1'u32)
          let fresh = mask2a and (not visited[nextU])
          if fresh != 0'u32:
            if (accept1 and (1'u32 shl nextU)) != 0'u32 and (fresh and accept2) != 0'u32:
              return dist
            visited[nextU] = visited[nextU] or fresh
            curLayer[nextU] = curLayer[nextU] or fresh
            var rem = fresh
            while rem != 0'u32:
              let nextV = lowBitIndex(rem)
              rem = rem and (rem - 1'u32)
              queueU[tail] = nextU
              queueV[tail] = nextV
              tail += 1
      let mask2b = nfa2.adjB[curV]
      if mask2b != 0'u32:
        var mask1b = nfa1.adjB[curU]
        while mask1b != 0'u32:
          let nextU = lowBitIndex(mask1b)
          mask1b = mask1b and (mask1b - 1'u32)
          let fresh = mask2b and (not visited[nextU])
          if fresh != 0'u32:
            if (accept1 and (1'u32 shl nextU)) != 0'u32 and (fresh and accept2) != 0'u32:
              return dist
            visited[nextU] = visited[nextU] or fresh
            curLayer[nextU] = curLayer[nextU] or fresh
            var rem = fresh
            while rem != 0'u32:
              let nextV = lowBitIndex(rem)
              rem = rem and (rem - 1'u32)
              queueU[tail] = nextU
              queueV[tail] = nextV
              tail += 1
    for i in 0 ..< count1:
      let bits = curLayer[i]
      if bits == 0'u32:
        continue
      var union2a = 0'u32
      var union2b = 0'u32
      var rem = bits
      while rem != 0'u32:
        let vIdx = lowBitIndex(rem)
        rem = rem and (rem - 1'u32)
        union2a = union2a or nfa2.adjA[vIdx]
        union2b = union2b or nfa2.adjB[vIdx]
      nextLayer[i] = nextLayer[i] or union2a or union2b
      var mask1Any = adj1Any[i]
      while mask1Any != 0'u32:
        let nextU = lowBitIndex(mask1Any)
        mask1Any = mask1Any and (mask1Any - 1'u32)
        nextLayer[nextU] = nextLayer[nextU] or bits
      if union2b != 0'u32:
        var mask1a = nfa1.adjA[i]
        while mask1a != 0'u32:
          let nextU = lowBitIndex(mask1a)
          mask1a = mask1a and (mask1a - 1'u32)
          nextLayer[nextU] = nextLayer[nextU] or union2b
      if union2a != 0'u32:
        var mask1b = nfa1.adjB[i]
        while mask1b != 0'u32:
          let nextU = lowBitIndex(mask1b)
          mask1b = mask1b and (mask1b - 1'u32)
          nextLayer[nextU] = nextLayer[nextU] or union2a
    let nextDist = dist + 1
    for i in 0 ..< count1:
      let fresh = nextLayer[i] and (not visited[i])
      nextLayer[i] = 0'u32
      if fresh != 0'u32:
        if (accept1 and (1'u32 shl i)) != 0'u32 and (fresh and accept2) != 0'u32:
          return nextDist
        visited[i] = visited[i] or fresh
      curLayer[i] = fresh
    dist = nextDist

proc main() =
  loadAllInput()
  let caseCount = readInt()
  var nfa1: Nfa
  var nfa2: Nfa
  for i in 0 ..< caseCount:
    readToken(exprFirst)
    readToken(exprSecond)
    buildNfa(exprFirst, nfa1)
    buildNfa(exprSecond, nfa2)
    writeIntLine(solvePair(nfa1, nfa2))
  flushOutput()

main()
{.pop.}
