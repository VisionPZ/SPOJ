{.push checks: off.}
{.passC: "-O3".}

import math, parseutils

const
  gridSide = 21
  rowStride = 22
  plotBytes = gridSide * rowStride
  flushBlockBytes = 1 shl 18
  pow10Table: array[23, float64] = [
    1e0, 1e1, 1e2, 1e3, 1e4, 1e5, 1e6, 1e7,
    1e8, 1e9, 1e10, 1e11, 1e12, 1e13, 1e14, 1e15,
    1e16, 1e17, 1e18, 1e19, 1e20, 1e21, 1e22
  ]

type
  TokenKind = enum
    tkConst, tkVar, tkAdd, tkSub, tkMul, tkDiv, tkPow

  Token = object
    kind: TokenKind
    value: float64

  Dual = object
    val: float64
    der: float64

proc readAllStdin(): string =
  var buffer = ""
  var chunk: array[65536, char]
  while true:
    let gotBytes = stdin.readBuffer(addr chunk[0], chunk.len)
    if gotBytes <= 0:
      break
    let prevLen = buffer.len
    buffer.setLen(prevLen + gotBytes)
    copyMem(addr buffer[prevLen], addr chunk[0], gotBytes)
  return buffer

proc readInt(data: string, pos: var int): int =
  while pos < data.len and data[pos] <= ' ':
    inc pos
  var sign = 1
  if pos < data.len and (data[pos] == '-' or data[pos] == '+'):
    if data[pos] == '-':
      sign = -1
    inc pos
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + (ord(data[pos]) - ord('0'))
    inc pos
  return sign * value

proc parseNumberToken(data: string, startPos: int, endPos: int): float64 =
  var idx = startPos
  var negative = false
  if idx < endPos and (data[idx] == '-' or data[idx] == '+'):
    negative = data[idx] == '-'
    inc idx
  var mantissa = 0'u64
  var sigDigits = 0
  var fracDigits = 0
  var inFrac = false
  var overflow = false
  while idx < endPos:
    let ch = data[idx]
    if ch == '.':
      inFrac = true
    elif ch >= '0' and ch <= '9':
      let digit = uint64(ord(ch) - ord('0'))
      if inFrac:
        inc fracDigits
      if sigDigits == 0 and digit == 0'u64:
        discard
      elif sigDigits < 15:
        mantissa = mantissa * 10'u64 + digit
        inc sigDigits
      else:
        overflow = true
        break
    else:
      overflow = true
      break
    inc idx
  if not overflow and fracDigits <= 22:
    if mantissa == 0'u64:
      return 0.0
    var scaled = float64(mantissa)
    if fracDigits > 0:
      scaled /= pow10Table[fracDigits]
    if negative:
      return -scaled
    return scaled
  var parsed = 0.0
  discard parseFloat(data[startPos ..< endPos], parsed)
  return parsed

proc parseLineTokens(data: string, pos: var int, tokens: var seq[Token]): bool =
  tokens.setLen(0)
  while pos < data.len:
    while pos < data.len and (data[pos] == ' ' or data[pos] == '\t' or data[pos] == '\r' or data[pos] == '\n'):
      inc pos
    if pos >= data.len:
      return false
    while pos < data.len and data[pos] != '\n':
      while pos < data.len and (data[pos] == ' ' or data[pos] == '\t' or data[pos] == '\r'):
        inc pos
      if pos >= data.len or data[pos] == '\n':
        break
      let startPos = pos
      while pos < data.len and data[pos] != ' ' and data[pos] != '\t' and data[pos] != '\r' and data[pos] != '\n':
        inc pos
      let tokLen = pos - startPos
      if tokLen == 1:
        case data[startPos]
        of 'x': tokens.add Token(kind: tkVar, value: 0.0)
        of '+': tokens.add Token(kind: tkAdd, value: 0.0)
        of '-': tokens.add Token(kind: tkSub, value: 0.0)
        of '*': tokens.add Token(kind: tkMul, value: 0.0)
        of '/': tokens.add Token(kind: tkDiv, value: 0.0)
        of '^': tokens.add Token(kind: tkPow, value: 0.0)
        else:
          tokens.add Token(kind: tkConst, value: float64(ord(data[startPos]) - ord('0')))
      else:
        tokens.add Token(kind: tkConst, value: parseNumberToken(data, startPos, pos))
    if pos < data.len and data[pos] == '\n':
      inc pos
    if tokens.len > 0:
      return true
  return false

proc evalPow(left: Dual, right: Dual): Dual {.inline.} =
  if right.der == 0.0:
    if right.val == 0.0:
      return Dual(val: 1.0, der: 0.0)
    if right.val == 1.0:
      return left
    let powered = pow(left.val, right.val)
    if left.val == 0.0:
      if right.val > 1.0 or left.der == 0.0:
        return Dual(val: powered, der: 0.0)
      return Dual(val: powered, der: right.val * pow(left.val, right.val - 1.0) * left.der)
    return Dual(val: powered, der: right.val * pow(left.val, right.val - 1.0) * left.der)
  let powered = pow(left.val, right.val)
  if left.val > 0.0:
    return Dual(val: powered, der: powered * (right.der * ln(left.val) + right.val * left.der / left.val))
  return Dual(val: powered, der: 0.0)

proc evalTokens(tokens: seq[Token], xValue: float64, stack: var seq[Dual]): Dual =
  var sp = 0
  if stack.len < tokens.len:
    stack.setLen(tokens.len)
  for idx in 0..<tokens.len:
    let tok = tokens[idx]
    case tok.kind
    of tkConst:
      stack[sp] = Dual(val: tok.value, der: 0.0)
      inc sp
    of tkVar:
      stack[sp] = Dual(val: xValue, der: 1.0)
      inc sp
    of tkAdd:
      if sp >= 2:
        let right = stack[sp - 1]
        let left = stack[sp - 2]
        stack[sp - 2] = Dual(val: left.val + right.val, der: left.der + right.der)
        dec sp
    of tkSub:
      if sp >= 2:
        let right = stack[sp - 1]
        let left = stack[sp - 2]
        stack[sp - 2] = Dual(val: left.val - right.val, der: left.der - right.der)
        dec sp
    of tkMul:
      if sp >= 2:
        let right = stack[sp - 1]
        let left = stack[sp - 2]
        stack[sp - 2] = Dual(
          val: left.val * right.val,
          der: left.der * right.val + left.val * right.der
        )
        dec sp
    of tkDiv:
      if sp >= 2:
        let right = stack[sp - 1]
        let left = stack[sp - 2]
        stack[sp - 2] = Dual(
          val: left.val / right.val,
          der: (left.der * right.val - left.val * right.der) / (right.val * right.val)
        )
        dec sp
    of tkPow:
      if sp >= 2:
        let right = stack[sp - 1]
        let left = stack[sp - 2]
        stack[sp - 2] = evalPow(left, right)
        dec sp
  if sp > 0:
    return stack[sp - 1]
  return Dual(val: 0.0, der: 0.0)

proc roundHalfAway(value: float64): int {.inline.} =
  if value >= 0.0:
    let base = floor(value)
    if value - base >= 0.5:
      return int(base) + 1
    return int(base)
  return 0

var emptyGrid: array[plotBytes, char]
for row in 0..<gridSide:
  let base = row * rowStride
  for col in 0..<gridSide:
    emptyGrid[base + col] = '.'
  emptyGrid[base + gridSide] = '\n'

let inputData = readAllStdin()
var scanPos = 0
let caseCount = readInt(inputData, scanPos)
while scanPos < inputData.len and inputData[scanPos] != '\n':
  inc scanPos
if scanPos < inputData.len:
  inc scanPos

var tokens = newSeqOfCap[Token](64)
var stack = newSeqOfCap[Dual](64)
var outputBuffer = newStringOfCap(flushBlockBytes + plotBytes)

for caseIdx in 0..<caseCount:
  if not parseLineTokens(inputData, scanPos, tokens):
    break
  var grid = emptyGrid
  for xInt in 0..<gridSide:
    let res = evalTokens(tokens, float64(xInt), stack)
    if res.val > -0.5 and res.val < 20.5:
      let yInt = roundHalfAway(res.val)
      grid[(20 - yInt) * rowStride + xInt] = '*'
    if res.der > -0.5 and res.der < 20.5:
      let dyInt = roundHalfAway(res.der)
      grid[(20 - dyInt) * rowStride + xInt] = '+'
  let prevLen = outputBuffer.len
  outputBuffer.setLen(prevLen + plotBytes)
  copyMem(addr outputBuffer[prevLen], addr grid[0], plotBytes)
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen(0)

if outputBuffer.len > 0:
  stdout.write outputBuffer
  outputBuffer.setLen(0)
