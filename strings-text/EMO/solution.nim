{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17

proc readStreamBytes(): string =
  var res = ""
  var chunk = newString(1 shl 16)
  while true:
    let got = readBuffer(stdin, addr chunk[0], chunk.len)
    if got <= 0:
      break
    let oldLen = res.len
    res.setLen(oldLen + got)
    copyMem(addr res[oldLen], addr chunk[0], got)
  return res

proc isAsciiSpace(value: char): bool =
  value == ' ' or value == '\t' or value == '\v' or value == '\f' or value == '\r'

proc isEmoticon(data: string, start, length: int): bool =
  if length < 2 or length > 5:
    return false
  let first = data[start]
  first == ':' or first == '-' or first == '>'

proc run() =
  let inputData = readStreamBytes()
  if inputData.len == 0:
    return
  var outputData = newString(flushBlockBytes + 65536)
  var outputLength = 0

  proc flushOutput() =
    if outputLength > 0:
      discard stdout.writeBuffer(addr outputData[0], outputLength)
      outputLength = 0

  proc emitByte(value: char) =
    outputData[outputLength] = value
    inc outputLength
    if outputLength >= flushBlockBytes:
      flushOutput()

  proc emitSlice(start, length: int) =
    var offset = 0
    while offset < length:
      outputData[outputLength] = inputData[start + offset]
      inc outputLength
      inc offset
      if outputLength >= flushBlockBytes:
        flushOutput()

  var keptStarts: seq[int] = @[]
  var keptLengths: seq[int] = @[]
  var lineStart = 0
  while lineStart < inputData.len:
    var lineEnd = lineStart
    while lineEnd < inputData.len and inputData[lineEnd] != '\n':
      inc lineEnd
    var contentEnd = lineEnd
    if contentEnd > lineStart and inputData[contentEnd - 1] == '\r':
      dec contentEnd
    if contentEnd - lineStart == 1 and inputData[lineStart] == '#':
      break
    keptStarts.setLen(0)
    keptLengths.setLen(0)
    var pendingEmoticon = false
    var scanPos = lineStart
    while scanPos < contentEnd:
      while scanPos < contentEnd and isAsciiSpace(inputData[scanPos]):
        inc scanPos
      if scanPos >= contentEnd:
        break
      let wordStart = scanPos
      while scanPos < contentEnd and not isAsciiSpace(inputData[scanPos]):
        inc scanPos
      let wordLength = scanPos - wordStart
      let wordIsEmoticon = isEmoticon(inputData, wordStart, wordLength)
      if wordIsEmoticon and pendingEmoticon:
        pendingEmoticon = false
        continue
      pendingEmoticon = wordIsEmoticon
      keptStarts.add(wordStart)
      keptLengths.add(wordLength)
    if keptStarts.len > 0:
      if isEmoticon(inputData, keptStarts[0], keptLengths[0]):
        emitByte(' ')
      for index in 0..<keptStarts.len:
        if index > 0:
          let wordIsDot = keptLengths[index] == 1 and inputData[keptStarts[index]] == '.'
          let previousIsEmoticon = isEmoticon(inputData, keptStarts[index - 1], keptLengths[index - 1])
          if not (wordIsDot and not previousIsEmoticon):
            emitByte(' ')
        emitSlice(keptStarts[index], keptLengths[index])
      emitByte('\n')
    lineStart = lineEnd + 1

  flushOutput()

run()
