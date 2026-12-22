{.push checks: off, stackTrace: off, lineTrace: off, assertions: off.}
{.passC: "-O3".}

const
  cookieTypeCount = 26
  answerModulo = 10007
  firstDigitValue = 48
  firstLetterValue = 97

var
  cookieCount = 0
  cookieTypes = ""
  binomialTable: seq[seq[int]]
  reduceMemo: seq[int16]
  colorMemo: seq[int16]
  matchMemo: seq[int16]

proc circularNext(index: int): int =
  if index + 1 < cookieCount: index + 1 else: 0

proc circularPrevious(index: int): int =
  if index - 1 >= 0: index - 1 else: cookieCount - 1

proc arcLength(start, finish: int): int =
  if finish >= start: finish - start + 1
  else: finish + cookieCount - start + 1

proc reduceMemoIndex(lo, mid, hi: int): int =
  (lo * cookieCount + mid) * cookieCount + hi

proc colorMemoIndex(start, finish, color: int): int =
  (start * cookieCount + finish) * cookieTypeCount + color

proc matchMemoIndex(a, b, c, d: int): int =
  ((a * cookieCount + b) * cookieCount + c) * cookieCount + d

proc mixWays(a, b, c: int): int =
  (binomialTable[a + b + c][a + b] * binomialTable[a + b][a]) mod answerModulo

proc reduceWays(lo, mid, hi: int): int
proc colorWays(start, finish, color: int): int
proc matchWays(a, b, c, d: int): int

proc reduceWays(lo, mid, hi: int): int =
  let totalSize = arcLength(lo, hi)
  if totalSize == 1:
    return 1
  let memoPos = reduceMemoIndex(lo, mid, hi)
  if reduceMemo[memoPos] >= 0:
    return int(reduceMemo[memoPos])
  var total = 0
  var leftEnd = lo
  while leftEnd != mid:
    let leftSize = arcLength(lo, leftEnd)
    if leftSize mod 2 == 1:
      var rightStart = hi
      while rightStart != mid:
        let rightSize = arcLength(rightStart, hi)
        if rightSize mod 2 == 1:
          let middleOps = (totalSize - leftSize - rightSize) div 2
          var ways = mixWays(middleOps, leftSize div 2, rightSize div 2)
          ways = (ways * reduceWays(circularNext(leftEnd), mid, circularPrevious(rightStart))) mod answerModulo
          ways = (ways * matchWays(lo, leftEnd, rightStart, hi)) mod answerModulo
          total = (total + ways) mod answerModulo
        rightStart = circularPrevious(rightStart)
    leftEnd = circularNext(leftEnd)
  reduceMemo[memoPos] = int16(total)
  total

proc matchWays(a, b, c, d: int): int =
  let memoPos = matchMemoIndex(a, b, c, d)
  if matchMemo[memoPos] >= 0:
    return int(matchMemo[memoPos])
  var total = 0
  for color in 0 ..< cookieTypeCount:
    total = (total + colorWays(a, b, color) * colorWays(c, d, color)) mod answerModulo
  matchMemo[memoPos] = int16(total)
  total

proc colorWays(start, finish, color: int): int =
  let memoPos = colorMemoIndex(start, finish, color)
  if colorMemo[memoPos] >= 0:
    return int(colorMemo[memoPos])
  var total = 0
  var rootPos = start
  let stopAfter = circularNext(finish)
  while rootPos != stopAfter:
    if int(cookieTypes[rootPos]) - firstLetterValue == color:
      total = (total + reduceWays(start, rootPos, finish)) mod answerModulo
    rootPos = circularNext(rootPos)
  colorMemo[memoPos] = int16(total)
  total

proc readInput() =
  var content = ""
  var lineBuffer = ""
  while readLine(stdin, lineBuffer):
    content.add lineBuffer
    content.add '\n'
  var scanPos = 0
  while scanPos < content.len and content[scanPos] notin {'0'..'9'}:
    inc scanPos
  var numberValue = 0
  while scanPos < content.len and content[scanPos] in {'0'..'9'}:
    numberValue = numberValue * 10 + (int(content[scanPos]) - firstDigitValue)
    inc scanPos
  cookieCount = numberValue
  while cookieTypes.len < cookieCount and scanPos < content.len:
    if content[scanPos] in {'a'..'z'}:
      cookieTypes.add content[scanPos]
    inc scanPos

proc prepareTables() =
  binomialTable = newSeq[seq[int]](cookieCount + 1)
  for row in 0 .. cookieCount:
    binomialTable[row] = newSeq[int](cookieCount + 1)
    binomialTable[row][0] = 1
    for col in 1 .. row:
      binomialTable[row][col] = (binomialTable[row - 1][col] + binomialTable[row - 1][col - 1]) mod answerModulo
  let cubeSize = cookieCount * cookieCount * cookieCount
  reduceMemo = newSeq[int16](cubeSize)
  for position in 0 ..< cubeSize: reduceMemo[position] = -1
  colorMemo = newSeq[int16](cookieCount * cookieCount * cookieTypeCount)
  for position in 0 ..< colorMemo.len: colorMemo[position] = -1
  let fourthSize = cubeSize * cookieCount
  matchMemo = newSeq[int16](fourthSize)
  for position in 0 ..< fourthSize: matchMemo[position] = -1

proc main() =
  readInput()
  prepareTables()
  var outputBuffer = ""
  if cookieCount mod 2 == 0:
    var total = 0
    for leftCut in 0 ..< cookieCount:
      for rightCut in 0 ..< cookieCount:
        if leftCut mod 2 == rightCut mod 2:
          continue
        let leftFinish = circularPrevious(rightCut)
        let rightFinish = circularPrevious(leftCut)
        var leftRoot = leftCut
        while leftRoot != rightCut:
          var rightRoot = rightCut
          while rightRoot != leftCut:
            if leftRoot <= rightRoot:
              var ways = (reduceWays(leftCut, leftRoot, leftFinish) * reduceWays(rightCut, rightRoot, rightFinish)) mod answerModulo
              ways = (ways * mixWays(0, arcLength(leftCut, leftFinish) div 2, arcLength(rightCut, rightFinish) div 2)) mod answerModulo
              total = (total + ways) mod answerModulo
            rightRoot = circularNext(rightRoot)
          leftRoot = circularNext(leftRoot)
    outputBuffer.add $total
    outputBuffer.add '\n'
  else:
    var total = 0
    for start in 0 ..< cookieCount:
      for mid in 0 ..< cookieCount:
        total = (total + reduceWays(start, mid, circularPrevious(start))) mod answerModulo
    outputBuffer.add $total
    outputBuffer.add '\n'
  stdout.write outputBuffer

main()
