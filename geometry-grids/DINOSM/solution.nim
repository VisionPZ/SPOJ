{.push checks: off.}
{.passC: "-O3".}

const digitBase = 48
const flushBlockBytes = 1 shl 18

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(): int =
  while scanPos < inputData.len and inputData[scanPos] != '-' and
        (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var negative = false
  if scanPos < inputData.len and inputData[scanPos] == '-':
    negative = true
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + (int(inputData[scanPos]) - digitBase)
    inc scanPos
  if negative:
    return -value
  return value

type
  Clearance = object
    kind: int
    amount: int64

const integerKind = 0
const rootKind = 1
const infiniteKind = 2

proc compareClearance(first, second: Clearance): int =
  if first.kind == second.kind:
    if first.amount < second.amount:
      return -1
    if first.amount > second.amount:
      return 1
    return 0
  if first.kind == integerKind:
    let doubled = 2 * first.amount
    let squared = doubled * doubled
    if squared < second.amount:
      return -1
    if squared > second.amount:
      return 1
    return 0
  return -compareClearance(second, first)

proc maxClearance(first, second: Clearance): Clearance =
  if compareClearance(first, second) >= 0:
    return first
  return second

proc integerSqrt(value: int64): int64 =
  var root = 0'i64
  var bit = 1'i64 shl 62
  var remaining = value
  while bit > 0:
    if remaining >= root + bit:
      remaining = remaining - (root + bit)
      root = (root shr 1) + bit
    else:
      root = root shr 1
    bit = bit shr 2
  return root

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

var xs: seq[int] = newSeq[int](300)
var ys: seq[int] = newSeq[int](300)

while true:
  let dinosaurCount = nextInt()
  let width = nextInt()
  let height = nextInt()
  if dinosaurCount < 0:
    break
  for index in 0..<dinosaurCount:
    xs[index] = nextInt()
    ys[index] = nextInt()
  let nodeCount = dinosaurCount + 4
  let leftWall = dinosaurCount
  let topWall = dinosaurCount + 1
  let bottomWall = dinosaurCount + 2
  let rightWall = dinosaurCount + 3
  var best = newSeq[Clearance](nodeCount)
  var visited = newSeq[bool](nodeCount)
  for node in 0..<nodeCount:
    best[node] = Clearance(kind: infiniteKind, amount: 0)
  best[leftWall] = Clearance(kind: integerKind, amount: 0)
  best[topWall] = Clearance(kind: integerKind, amount: 0)
  var answer = Clearance(kind: infiniteKind, amount: 0)
  for _ in 0..<nodeCount:
    var chosen = -1
    for node in 0..<nodeCount:
      if not visited[node] and best[node].kind != infiniteKind:
        if chosen < 0 or compareClearance(best[node], best[chosen]) < 0:
          chosen = node
    if chosen < 0:
      break
    visited[chosen] = true
    if chosen == bottomWall or chosen == rightWall:
      answer = best[chosen]
      break
    for node in 0..<nodeCount:
      if visited[node]:
        continue
      var weight = Clearance(kind: infiniteKind, amount: 0)
      if chosen < dinosaurCount and node < dinosaurCount:
        let dx = int64(xs[chosen] - xs[node])
        let dy = int64(ys[chosen] - ys[node])
        weight = Clearance(kind: rootKind, amount: dx * dx + dy * dy)
      elif chosen < dinosaurCount or node < dinosaurCount:
        var dinosaur = chosen
        var wall = node
        if node < dinosaurCount:
          dinosaur = node
          wall = chosen
        var distance = 0
        if wall == leftWall:
          distance = xs[dinosaur]
        elif wall == rightWall:
          distance = width - xs[dinosaur]
        elif wall == bottomWall:
          distance = ys[dinosaur]
        else:
          distance = height - ys[dinosaur]
        weight = Clearance(kind: integerKind, amount: int64(distance))
      else:
        continue
      let candidate = maxClearance(best[chosen], weight)
      if best[node].kind == infiniteKind or compareClearance(candidate, best[node]) < 0:
        best[node] = candidate
  var thousandths: int64
  if answer.kind == integerKind:
    thousandths = answer.amount * 1000
  else:
    thousandths = (integerSqrt(1000000 * answer.amount) + 1) div 2
  appendOutput($(thousandths div 1000))
  appendOutput(".")
  let fraction = thousandths mod 1000
  if fraction < 100:
    appendOutput("0")
  if fraction < 10:
    appendOutput("0")
  appendOutput($fraction)
  appendOutput("\n")

stdout.write outputBuffer
outputBuffer.setLen 0
