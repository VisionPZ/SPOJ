{.push checks: off.}
{.passC: "-O3".}

const
  Unreachable = 1000000000'i32
  FlushThreshold = 1 shl 18

proc isSpace(symbol: char): bool {.inline.} =
  ord(symbol) <= 32

proc readAllInput(): string =
  var lineBuffer = newStringOfCap(4096)
  result = newStringOfCap(131072)
  while readLine(stdin, lineBuffer):
    result.add(lineBuffer)
    result.add('\n')

proc nextInt(rawInput: string; cursor: var int): int =
  let totalLen = rawInput.len
  while cursor < totalLen and isSpace(rawInput[cursor]):
    cursor += 1
  var value = 0
  while cursor < totalLen and not isSpace(rawInput[cursor]):
    value = value * 10 + (ord(rawInput[cursor]) - ord('0'))
    cursor += 1
  result = value

proc nextTokenRange(rawInput: string; cursor: var int; startPos: var int; endPos: var int) =
  let totalLen = rawInput.len
  while cursor < totalLen and isSpace(rawInput[cursor]):
    cursor += 1
  startPos = cursor
  while cursor < totalLen and not isSpace(rawInput[cursor]):
    cursor += 1
  endPos = cursor

proc main() =
  let rawInput = readAllInput()
  var cursor = 0
  if rawInput.len == 0:
    return
  let testCount = nextInt(rawInput, cursor)

  var atomChar = newSeq[char](128)
  var atomKind = newSeq[uint8](128)
  var curStart = newSeq[int32](129)
  var nextStart = newSeq[int32](129)
  var outputBuffer = newStringOfCap(FlushThreshold + 4096)

  for _ in 0 ..< testCount:
    var textStart = 0
    var textEnd = 0
    nextTokenRange(rawInput, cursor, textStart, textEnd)
    let textLen = textEnd - textStart
    let queryCount = nextInt(rawInput, cursor)

    for _ in 0 ..< queryCount:
      var patStart = 0
      var patEnd = 0
      nextTokenRange(rawInput, cursor, patStart, patEnd)
      let patLen = patEnd - patStart
      if patLen > atomChar.len:
        atomChar.setLen(patLen)
        atomKind.setLen(patLen)
        curStart.setLen(patLen + 1)
        nextStart.setLen(patLen + 1)

      var atomCount = 0
      var patIdx = patStart
      while patIdx < patEnd:
        let letter = rawInput[patIdx]
        patIdx += 1
        var kind = 0'u8
        if patIdx < patEnd:
          let modifier = rawInput[patIdx]
          if modifier == '?':
            kind = 1'u8
            patIdx += 1
          elif modifier == '*':
            kind = 2'u8
            patIdx += 1
          elif modifier == '+':
            kind = 3'u8
            patIdx += 1
        atomChar[atomCount] = letter
        atomKind[atomCount] = kind
        atomCount += 1

      for j in 0 .. atomCount:
        curStart[j] = Unreachable

      var bestStart = Unreachable
      var bestEnd = -1'i32

      for pos in 0 .. textLen:
        curStart[0] = int32(pos)
        for j in 0 ..< atomCount:
          let kind = atomKind[j]
          if kind == 1'u8 or kind == 2'u8:
            let prevStart = curStart[j]
            if prevStart < curStart[j + 1]:
              curStart[j + 1] = prevStart

        let finishStart = curStart[atomCount]
        if finishStart < Unreachable and finishStart <= bestStart:
          bestStart = finishStart
          bestEnd = int32(pos)

        if pos == textLen:
          break

        let currentChar = rawInput[textStart + pos]
        for j in 1 .. atomCount:
          nextStart[j] = Unreachable

        var minActive = Unreachable
        for j in 0 ..< atomCount:
          if atomChar[j] == currentChar:
            let enterStart = curStart[j]
            var bestNext = nextStart[j + 1]
            if enterStart < bestNext:
              bestNext = enterStart
            if atomKind[j] >= 2'u8:
              let stayStart = curStart[j + 1]
              if stayStart < bestNext:
                bestNext = stayStart
            nextStart[j + 1] = bestNext
            if bestNext < minActive:
              minActive = bestNext

        if minActive > bestStart:
          break

        swap(curStart, nextStart)

      if bestStart == Unreachable:
        outputBuffer.add("-1\n")
      else:
        let sliceStart = textStart + int(bestStart)
        let sliceEnd = textStart + int(bestEnd)
        for i in sliceStart ..< sliceEnd:
          outputBuffer.add(rawInput[i])
        outputBuffer.add('\n')

      if outputBuffer.len >= FlushThreshold:
        write(stdout, outputBuffer)
        outputBuffer.setLen(0)

  if outputBuffer.len > 0:
    write(stdout, outputBuffer)

main()
