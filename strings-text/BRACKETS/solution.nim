{.push checks: off.}
{.passC: "-O3".}

const
  ReadChunkBytes = 1 shl 16
  FlushBlockBytes = 1 shl 18
  MaxNodes = 512
  StackCap = 512
  TaskStackCap = 1024

var
  inputData = ""
  scanPos = 0
  outputBuffer = newStringOfCap(FlushBlockBytes + 1024)
  nodeOp: array[MaxNodes, char]
  nodeLeft: array[MaxNodes, int]
  nodeRight: array[MaxNodes, int]
  opStack: array[StackCap, char]
  valStack: array[StackCap, int]
  taskStack: array[TaskStackCap, int]

proc readAllStdin(): string =
  var chunk = newString(ReadChunkBytes)
  result = newStringOfCap(ReadChunkBytes)
  while true:
    let got = stdin.readBuffer(addr chunk[0], ReadChunkBytes)
    if got <= 0:
      break
    let oldLen = result.len
    result.setLen(oldLen + got)
    copyMem(addr result[oldLen], addr chunk[0], got)

proc flushOutput() =
  if outputBuffer.len > 0:
    discard stdout.writeBuffer(addr outputBuffer[0], outputBuffer.len)
    outputBuffer.setLen(0)

proc readNextInt(value: var int): bool =
  let dataLen = inputData.len
  while scanPos < dataLen and inputData[scanPos] <= ' ':
    inc scanPos
  if scanPos >= dataLen:
    return false
  var acc = 0
  while scanPos < dataLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    acc = acc * 10 + (ord(inputData[scanPos]) - ord('0'))
    inc scanPos
  value = acc
  return true

proc readNextExpr(exprStart: var int, exprEnd: var int): bool =
  let dataLen = inputData.len
  while scanPos < dataLen and inputData[scanPos] <= ' ':
    inc scanPos
  if scanPos >= dataLen:
    return false
  exprStart = scanPos
  while scanPos < dataLen and inputData[scanPos] > ' ':
    inc scanPos
  exprEnd = scanPos
  return true

proc precedenceOf(op: char): int =
  case op
  of '+', '-':
    return 1
  of '*', '/', '%':
    return 2
  else:
    return 0

proc appendSlice(sliceStart: int, sliceEnd: int) =
  for idx in sliceStart ..< sliceEnd:
    outputBuffer.add(inputData[idx])

proc reduceTopOperator(nodeCount: var int, opTop: var int, valTop: var int) =
  dec opTop
  let op = opStack[opTop]
  dec valTop
  let rightNode = valStack[valTop]
  dec valTop
  let leftNode = valStack[valTop]
  let newNode = nodeCount
  inc nodeCount
  nodeOp[newNode] = op
  nodeLeft[newNode] = leftNode
  nodeRight[newNode] = rightNode
  valStack[valTop] = newNode
  inc valTop

proc parenthesizeExpr(exprStart: int, exprEnd: int) =
  var nodeCount = 0
  var opTop = 0
  var valTop = 0
  var pos = exprStart
  while pos < exprEnd:
    let ch = inputData[pos]
    if ch >= '0' and ch <= '9':
      let numStart = pos
      while pos < exprEnd and inputData[pos] >= '0' and inputData[pos] <= '9':
        inc pos
      let leafNode = nodeCount
      inc nodeCount
      nodeOp[leafNode] = '\0'
      nodeLeft[leafNode] = numStart
      nodeRight[leafNode] = pos
      valStack[valTop] = leafNode
      inc valTop
    elif ch == '(':
      opStack[opTop] = '('
      inc opTop
      inc pos
    elif ch == ')':
      while opTop > 0 and opStack[opTop - 1] != '(':
        reduceTopOperator(nodeCount, opTop, valTop)
      if opTop > 0:
        dec opTop
      inc pos
    else:
      let curPrec = precedenceOf(ch)
      while opTop > 0 and precedenceOf(opStack[opTop - 1]) >= curPrec:
        reduceTopOperator(nodeCount, opTop, valTop)
      opStack[opTop] = ch
      inc opTop
      inc pos
  while opTop > 0:
    reduceTopOperator(nodeCount, opTop, valTop)
  if valTop <= 0:
    outputBuffer.add('\n')
    return
  let rootNode = valStack[valTop - 1]
  if nodeOp[rootNode] == '\0':
    outputBuffer.add('(')
    appendSlice(nodeLeft[rootNode], nodeRight[rootNode])
    outputBuffer.add(')')
  else:
    var taskTop = 0
    taskStack[taskTop] = rootNode
    inc taskTop
    while taskTop > 0:
      dec taskTop
      let task = taskStack[taskTop]
      if task < 0:
        outputBuffer.add(char(-task))
      elif nodeOp[task] == '\0':
        appendSlice(nodeLeft[task], nodeRight[task])
      else:
        taskStack[taskTop] = -ord(')')
        inc taskTop
        taskStack[taskTop] = nodeRight[task]
        inc taskTop
        taskStack[taskTop] = -ord(nodeOp[task])
        inc taskTop
        taskStack[taskTop] = nodeLeft[task]
        inc taskTop
        taskStack[taskTop] = -ord('(')
        inc taskTop
  outputBuffer.add('\n')

proc solve() =
  inputData = readAllStdin()
  var testCaseCount = 0
  if not readNextInt(testCaseCount):
    return
  for caseIndex in 1..testCaseCount:
    var exprStart = 0
    var exprEnd = 0
    if not readNextExpr(exprStart, exprEnd):
      break
    parenthesizeExpr(exprStart, exprEnd)
    if outputBuffer.len >= FlushBlockBytes:
      flushOutput()
  flushOutput()

solve()
