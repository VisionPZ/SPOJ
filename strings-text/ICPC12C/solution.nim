{.push checks: off.}
{.passC: "-O3".}

const
  AlphabetSize = 26
  MaxStringLen = 100000
  InputBufSize = 1 shl 18
  OutputBufSize = 1 shl 18
  FirstDigitValue = ord('0')
  FirstLetterValue = ord('a')
  YesLine = "YES\n"
  NoLine = "NO\n"

var
  inputBuf: array[InputBufSize, char]
  inputPos: int
  inputLen: int
  outputBuf: array[OutputBufSize, char]
  outputPos: int
  encryptedBuf: array[MaxStringLen, uint8]
  originalBuf: array[MaxStringLen, uint8]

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

  var acc = 0
  while ch >= '0' and ch <= '9':
    acc = acc * 10 + (ord(ch) - FirstDigitValue)
    if inputPos >= inputLen:
      if not refillInput():
        break
    ch = inputBuf[inputPos]
    inc inputPos

  parsed = acc
  result = true

proc readNextWord(targetBuf: var array[MaxStringLen, uint8]; wordLen: var int): bool =
  var ch = '\0'
  while true:
    if inputPos >= inputLen:
      if not refillInput():
        return false
    ch = inputBuf[inputPos]
    inc inputPos
    if ch > ' ':
      break

  var count = 0
  while true:
    targetBuf[count] = uint8(ord(ch) - FirstLetterValue)
    inc count
    if inputPos >= inputLen:
      if not refillInput():
        break
    ch = inputBuf[inputPos]
    inc inputPos
    if ch <= ' ':
      break

  wordLen = count
  result = true

proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0

proc writeLineText(text: string) =
  if outputPos + text.len >= OutputBufSize:
    flushOutput()
  for idx in 0 ..< text.len:
    outputBuf[outputPos] = text[idx]
    inc outputPos

proc hasMatchingWindow(encryptedLen: int; originalLen: int): bool =
  if originalLen > encryptedLen:
    return false

  var balance: array[AlphabetSize, int32]
  for idx in 0 ..< originalLen:
    dec balance[int(originalBuf[idx])]
    inc balance[int(encryptedBuf[idx])]

  var nonzeroCount = 0
  for letter in 0 ..< AlphabetSize:
    if balance[letter] != 0'i32:
      inc nonzeroCount

  if nonzeroCount == 0:
    return true

  for rightPos in originalLen ..< encryptedLen:
    let enterLetter = int(encryptedBuf[rightPos])
    let leaveLetter = int(encryptedBuf[rightPos - originalLen])
    if enterLetter != leaveLetter:
      if balance[enterLetter] == 0'i32:
        inc nonzeroCount
      inc balance[enterLetter]
      if balance[enterLetter] == 0'i32:
        dec nonzeroCount

      if balance[leaveLetter] == 0'i32:
        inc nonzeroCount
      dec balance[leaveLetter]
      if balance[leaveLetter] == 0'i32:
        dec nonzeroCount

      if nonzeroCount == 0:
        return true

  result = false

proc solveAll() =
  var caseCount = 0
  if not readNextInt(caseCount):
    return

  for caseIdx in 0 ..< caseCount:
    var encryptedLen = 0
    var originalLen = 0
    if not readNextWord(encryptedBuf, encryptedLen):
      break
    if not readNextWord(originalBuf, originalLen):
      break

    if hasMatchingWindow(encryptedLen, originalLen):
      writeLineText(YesLine)
    else:
      writeLineText(NoLine)

  flushOutput()

solveAll()
