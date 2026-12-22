{.push checks: off.}
{.passC: "-O3".}

const
  OutChunkSize = 1 shl 18

proc cFread(buffer: pointer, size: csize, count: csize, stream: File): csize {.importc: "fread", header: "<stdio.h>".}
proc cFwrite(buffer: pointer, size: csize, count: csize, stream: File): csize {.importc: "fwrite", header: "<stdio.h>".}
proc cSnprintf(buffer: cstring, size: csize, fmt: cstring): cint {.importc: "snprintf", header: "<stdio.h>", varargs.}

var fourDecFmt: array[5, char] = [char(37), '.', '4', 'f', '\0']

proc loadStdin(): string =
  var chunks = newStringOfCap(1 shl 18)
  var scratch: array[1 shl 16, char]
  while true:
    let got = cFread(addr scratch[0], 1.csize, scratch.len.csize, stdin)
    if got == 0.csize:
      break
    let prevLen = chunks.len
    chunks.setLen(prevLen + int(got))
    copyMem(addr chunks[prevLen], addr scratch[0], int(got))
  return chunks

proc skipSpaces(inputData: string, pos: var int) {.inline.} =
  while pos < inputData.len and inputData[pos] <= ' ':
    inc pos

proc powTenDiv(value: float64, expShift: int): float64 {.inline.} =
  const tenPows: array[23, float64] = [
    1.0, 1e1, 1e2, 1e3, 1e4, 1e5, 1e6, 1e7, 1e8, 1e9, 1e10, 1e11,
    1e12, 1e13, 1e14, 1e15, 1e16, 1e17, 1e18, 1e19, 1e20, 1e21, 1e22
  ]
  var shifted = value
  var shift = expShift
  while shift <= -22:
    shifted /= 1e22
    shift += 22
  while shift >= 22:
    shifted *= 1e22
    shift -= 22
  if shift < 0:
    shifted /= tenPows[-shift]
  elif shift > 0:
    shifted *= tenPows[shift]
  return shifted

proc readFloat(inputData: string, pos: var int): float64 =
  skipSpaces(inputData, pos)
  var negative = false
  if pos < inputData.len and (inputData[pos] == '-' or inputData[pos] == '+'):
    negative = inputData[pos] == '-'
    inc pos
  var mantissa: int64 = 0
  var mantissaDigits = 0
  var expShift = 0
  while pos < inputData.len and inputData[pos] >= '0' and inputData[pos] <= '9':
    let digit = int64(ord(inputData[pos]) - ord('0'))
    if mantissaDigits < 18:
      if mantissa > 0 or digit > 0:
        mantissa = mantissa * 10'i64 + digit
        inc mantissaDigits
    else:
      inc expShift
    inc pos
  if pos < inputData.len and inputData[pos] == '.':
    inc pos
    while pos < inputData.len and inputData[pos] >= '0' and inputData[pos] <= '9':
      let digit = int64(ord(inputData[pos]) - ord('0'))
      if mantissaDigits < 18:
        if mantissa > 0 or digit > 0:
          mantissa = mantissa * 10'i64 + digit
          inc mantissaDigits
        dec expShift
      inc pos
  if pos < inputData.len and (inputData[pos] == 'e' or inputData[pos] == 'E'):
    inc pos
    var expNeg = false
    if pos < inputData.len and (inputData[pos] == '-' or inputData[pos] == '+'):
      expNeg = inputData[pos] == '-'
      inc pos
    var expVal = 0
    while pos < inputData.len and inputData[pos] >= '0' and inputData[pos] <= '9':
      if expVal < 1000:
        expVal = expVal * 10 + (ord(inputData[pos]) - ord('0'))
      inc pos
    if expNeg:
      expShift -= expVal
    else:
      expShift += expVal
  if mantissa == 0:
    return 0.0
  var value = powTenDiv(float64(mantissa), expShift)
  if negative:
    value = -value
  return value

proc readInt(inputData: string, pos: var int): int =
  skipSpaces(inputData, pos)
  var negative = false
  if pos < inputData.len and (inputData[pos] == '-' or inputData[pos] == '+'):
    negative = inputData[pos] == '-'
    inc pos
  var value = 0
  while pos < inputData.len and inputData[pos] >= '0' and inputData[pos] <= '9':
    value = value * 10 + (ord(inputData[pos]) - ord('0'))
    inc pos
  if negative:
    value = -value
  return value

proc powInt(baseVal: float64, exponent: int): float64 {.inline.} =
  var resultVal = 1.0
  var factor = baseVal
  var remaining = exponent
  while remaining > 0:
    if (remaining and 1) != 0:
      resultVal *= factor
    factor *= factor
    remaining = remaining shr 1
  return resultVal

proc flushOutput(buffer: var string) =
  if buffer.len > 0:
    discard cFwrite(addr buffer[0], 1.csize, buffer.len.csize, stdout)
    buffer.setLen(0)

proc appendFourDecimals(buffer: var string, value: float64) =
  var clamped = value
  if clamped < 0.0:
    clamped = 0.0
  elif clamped > 1.0:
    clamped = 1.0
  var fmtBuf: array[32, char]
  let written = int(cSnprintf(cast[cstring](addr fmtBuf[0]), fmtBuf.len.csize, cast[cstring](addr fourDecFmt[0]), cdouble(clamped)))
  let startLen = buffer.len
  buffer.setLen(startLen + written + 1)
  copyMem(addr buffer[startLen], addr fmtBuf[0], written)
  buffer[startLen + written] = '\n'
  if buffer.len >= OutChunkSize:
    flushOutput(buffer)

proc main() =
  let inputData = loadStdin()
  var pos = 0
  skipSpaces(inputData, pos)
  if pos >= inputData.len:
    return
  let testCases = readInt(inputData, pos)
  var outputBuf = newStringOfCap(OutChunkSize + 64)
  for caseIndex in 0 ..< testCases:
    let clearProb = readFloat(inputData, pos)
    let playerCount = readInt(inputData, pos)
    let levelCount = readInt(inputData, pos)
    var answer = 0.0
    if clearProb > 0.0 and clearProb < 1.0:
      let failProb = 1.0 - clearProb
      var levelPower = 1.0
      var totalProb = 0.0
      let otherPlayers = playerCount - 1
      for k in 1 .. levelCount:
        levelPower *= clearProb
        if levelPower == 0.0:
          break
        totalProb += levelPower * failProb * powInt(1.0 - levelPower, otherPlayers)
      answer = float64(playerCount) * totalProb
    appendFourDecimals(outputBuf, answer)
  flushOutput(outputBuf)

main()
{.pop.}
