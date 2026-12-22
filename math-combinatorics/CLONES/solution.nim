{.push checks: off.}
{.passC: "-O3".}

const
  moduloValue: int64 = 1000003
  inverseOfTwo: int64 = 500002
  atomCount = 16
  allAtomsMask = (1 shl atomCount) - 1
  zeroPreservingBit = 0
  onePreservingBit = 1
  selfDualBit = 2
  affineBit = 3
  firstDigitValue = 48
  flushBlockBytes = 1 shl 18

proc buildCloneMask(bitPosition: int): int =
  result = 0
  for atomMask in 0..<atomCount:
    if (atomMask and (1 shl bitPosition)) != 0:
      result = result or (1 shl atomMask)

const
  zeroMask = buildCloneMask(zeroPreservingBit)
  oneMask = buildCloneMask(onePreservingBit)
  dualMask = buildCloneMask(selfDualBit)
  affineMask = buildCloneMask(affineBit)

proc computeAtomCounts(arity: int): array[atomCount, int64] =
  var powerOfTwoPower: int64 = 2
  var previousPowerOfTwoPower: int64 = 2
  for step in 1..arity:
    previousPowerOfTwoPower = powerOfTwoPower
    powerOfTwoPower = (powerOfTwoPower * powerOfTwoPower) mod moduloValue
  let countAll = powerOfTwoPower
  let countOneFixed = (countAll * inverseOfTwo) mod moduloValue
  let countTwoFixed = (countOneFixed * inverseOfTwo) mod moduloValue
  let countSelfDual = previousPowerOfTwoPower
  let countSelfDualFixed = (countSelfDual * inverseOfTwo) mod moduloValue
  var linearCountMinusOne: int64 = 1
  for step in 1..(arity - 1):
    linearCountMinusOne = (linearCountMinusOne * 2) mod moduloValue
  let linearCount = (linearCountMinusOne * 2) mod moduloValue
  let linearCountPlusOne = (linearCount * 2) mod moduloValue
  for mask in 0..<atomCount:
    let needZero = (mask and (1 shl zeroPreservingBit)) != 0
    let needOne = (mask and (1 shl onePreservingBit)) != 0
    let needDual = (mask and (1 shl selfDualBit)) != 0
    let needAffine = (mask and (1 shl affineBit)) != 0
    if needAffine:
      if (needZero and needOne) or (needDual and (needZero or needOne)):
        result[mask] = linearCountMinusOne
      elif needZero or needOne or needDual:
        result[mask] = linearCount
      else:
        result[mask] = linearCountPlusOne
    elif needDual:
      if needZero or needOne:
        result[mask] = countSelfDualFixed
      else:
        result[mask] = countSelfDual
    else:
      if needZero and needOne:
        result[mask] = countTwoFixed
      elif needZero or needOne:
        result[mask] = countOneFixed
      else:
        result[mask] = countAll
  for bitIndex in 0..3:
    let bitMask = 1 shl bitIndex
    for mask in 0..<atomCount:
      if (mask and bitMask) == 0:
        var difference = result[mask] - result[mask or bitMask]
        if difference < 0:
          difference += moduloValue
        result[mask] = difference

proc nextInt(buffer: string, scanPos: var int): int =
  let totalLen = buffer.len
  while scanPos < totalLen and (buffer[scanPos] < '0' or buffer[scanPos] > '9'):
    inc scanPos
  var value = 0
  while scanPos < totalLen and buffer[scanPos] >= '0' and buffer[scanPos] <= '9':
    value = value * 10 + (int(buffer[scanPos]) - firstDigitValue)
    inc scanPos
  return value

proc skipLineSpaces(buffer: string, scanPos: var int) =
  let totalLen = buffer.len
  while scanPos < totalLen:
    let ch = buffer[scanPos]
    if ch == ' ' or ch == '\t' or ch == '\r':
      inc scanPos
    else:
      break

proc skipAnyWhitespace(buffer: string, scanPos: var int) =
  let totalLen = buffer.len
  while scanPos < totalLen:
    let ch = buffer[scanPos]
    if ch == ' ' or ch == '\t' or ch == '\r' or ch == '\n':
      inc scanPos
    else:
      break

proc parseExpression(buffer: string, scanPos: var int): int

proc parseUnary(buffer: string, scanPos: var int): int =
  skipLineSpaces(buffer, scanPos)
  if scanPos >= buffer.len:
    return 0
  let symbol = buffer[scanPos]
  if symbol == '!':
    inc scanPos
    return (not parseUnary(buffer, scanPos)) and allAtomsMask
  elif symbol == '(':
    inc scanPos
    let innerMask = parseExpression(buffer, scanPos)
    skipLineSpaces(buffer, scanPos)
    if scanPos < buffer.len and buffer[scanPos] == ')':
      inc scanPos
    return innerMask
  else:
    inc scanPos
    case symbol
    of 'Z':
      return zeroMask
    of 'P':
      return oneMask
    of 'D':
      return dualMask
    of 'A':
      return affineMask
    else:
      return 0

proc parseExpression(buffer: string, scanPos: var int): int =
  var leftMask = parseUnary(buffer, scanPos)
  let totalLen = buffer.len
  while scanPos < totalLen:
    skipLineSpaces(buffer, scanPos)
    if scanPos >= totalLen:
      break
    let opSymbol = buffer[scanPos]
    if opSymbol == 'v':
      inc scanPos
      leftMask = leftMask or parseUnary(buffer, scanPos)
    elif opSymbol == '^':
      inc scanPos
      leftMask = leftMask and parseUnary(buffer, scanPos)
    elif opSymbol == '\\':
      inc scanPos
      let rightMask = parseUnary(buffer, scanPos)
      leftMask = leftMask and ((not rightMask) and allAtomsMask)
    else:
      break
  return leftMask

proc solve() =
  var inputData = ""
  var currentLine = ""
  while readLine(stdin, currentLine):
    inputData.add(currentLine)
    inputData.add('\n')
  var scanPos = 0
  let arity = nextInt(inputData, scanPos)
  let queryCount = nextInt(inputData, scanPos)
  let atomCounts = computeAtomCounts(arity)
  var outputBuffer = ""
  for queryIndex in 0..<queryCount:
    skipAnyWhitespace(inputData, scanPos)
    let resultMask = parseExpression(inputData, scanPos)
    var totalCount: int64 = 0
    for atomMask in 0..<atomCount:
      if (resultMask and (1 shl atomMask)) != 0:
        totalCount += atomCounts[atomMask]
        if totalCount >= moduloValue:
          totalCount -= moduloValue
    outputBuffer.add($totalCount)
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

solve()
