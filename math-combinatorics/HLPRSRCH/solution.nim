{.push checks: off.}
{.passC: "-O3".}

const digitBase = 1000000000'i64

type BigNumber = seq[int64]

proc fromInt(value: int64): BigNumber =
  var rest = value
  if rest == 0:
    return @[0'i64]
  while rest > 0:
    result.add(rest mod digitBase)
    rest = rest div digitBase

proc mulAdd(factor: BigNumber, multiplier: int64, addend: BigNumber): BigNumber =
  var length = factor.len
  if addend.len > length:
    length = addend.len
  result = newSeq[int64](length + 1)
  var carry = 0'i64
  for index in 0..<length:
    var value = carry
    if index < factor.len:
      value += factor[index] * multiplier
    if index < addend.len:
      value += addend[index]
    result[index] = value mod digitBase
    carry = value div digitBase
  result[length] = carry
  while result.len > 1 and result[result.len - 1] == 0:
    result.setLen(result.len - 1)

proc toDecimal(value: BigNumber): string =
  result = $value[value.len - 1]
  var index = value.len - 2
  while index >= 0:
    var limb = $value[index]
    var pad = 9 - limb.len
    while pad > 0:
      result.add '0'
      pad -= 1
    result.add limb
    index -= 1

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add ' '

var scanPos = 0

proc nextInt(): int64 =
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var value = 0'i64
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + (int64(inputData[scanPos]) - 48)
    inc scanPos
  value

let initialCount = nextInt()
let initialMature = nextInt()
let maturationTime = nextInt()
let birthRate = nextInt()
let elapsed = nextInt()

let blockCount = elapsed div maturationTime
var previous = fromInt(initialMature)
var current = fromInt(initialCount)
var blockIndex = 2'i64
while blockIndex <= blockCount:
  let nextValue = mulAdd(previous, birthRate, current)
  previous = current
  current = nextValue
  inc blockIndex

let answer = mulAdd(previous, birthRate, current)
stdout.write(toDecimal(answer))
stdout.write('\n')
