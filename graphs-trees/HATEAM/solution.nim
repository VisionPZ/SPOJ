{.push checks: off, stackTrace: off, lineTrace: off, assertions: off.}
{.passC: "-O3".}

import algorithm

var inputData = ""
var lineBuffer = ""
while readLine(stdin, lineBuffer):
  inputData.add lineBuffer
  inputData.add ' '

var scanPos = 0

proc nextInt(): int =
  while scanPos < inputData.len and inputData[scanPos] notin {'0'..'9'}:
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    value = value * 10 + (int(inputData[scanPos]) - 48)
    inc scanPos
  value

const maxRow = 31
const maxColumn = 1002

proc findRoot(parent: var seq[int], node: int): int =
  var current = node
  while parent[current] != current:
    parent[current] = parent[parent[current]]
    current = parent[current]
  current

proc hasEdge(adjacency: seq[seq[int]], first, second: int): bool =
  var low = 0
  var high = adjacency[first].len - 1
  while low <= high:
    let middle = (low + high) div 2
    if adjacency[first][middle] == second:
      return true
    elif adjacency[first][middle] < second:
      low = middle + 1
    else:
      high = middle - 1
  false

proc byColumnAscending(column: seq[int], first, second: int): int =
  column[first] - column[second]

proc byColumnDescending(column: seq[int], first, second: int): int =
  column[second] - column[first]

var outputBuffer = ""
let caseCount = nextInt()
for caseIndex in 1..caseCount:
  let playerCount = nextInt()
  var playerColumn = newSeq[int](playerCount)
  var playerRow = newSeq[int](playerCount)
  for player in 0..<playerCount:
    playerColumn[player] = nextInt()
    playerRow[player] = nextInt()

  var nextRight = newSeq[seq[int]](maxRow + 2)
  for row in 0..<nextRight.len:
    nextRight[row] = newSeq[int](maxColumn + 2)
  for player in 0..<playerCount:
    nextRight[playerRow[player]][playerColumn[player]] = player + 1
  for row in 0..<nextRight.len:
    var nearest = 0
    for column in countdown(maxColumn + 1, 0):
      if nextRight[row][column] != 0:
        nearest = nextRight[row][column]
      nextRight[row][column] = nearest

  var adjacency = newSeq[seq[int]](playerCount)
  var parent = newSeq[int](playerCount)
  for player in 0..<playerCount:
    parent[player] = player
  var edgeCount = 0
  var hasCycle = false
  for player in 0..<playerCount:
    let column = playerColumn[player]
    let row = playerRow[player]
    for neighbourRow in [row - 1, row, row + 1]:
      if neighbourRow < 0 or neighbourRow >= nextRight.len:
        continue
      let other = nextRight[neighbourRow][column + 1] - 1
      if other < 0:
        continue
      adjacency[player].add other
      adjacency[other].add player
      inc edgeCount
      let rootFirst = findRoot(parent, player)
      let rootSecond = findRoot(parent, other)
      if rootFirst == rootSecond:
        hasCycle = true
      else:
        parent[rootFirst] = rootSecond

  for player in 0..<playerCount:
    adjacency[player] = sorted(adjacency[player], proc(first, second: int): int = first - second)

  var answer = 1
  if edgeCount > 0:
    if not hasCycle:
      answer = 2
    else:
      answer = 3
      for vertex in 0..<playerCount:
        if adjacency[vertex].len mod 2 == 0 or adjacency[vertex].len < 3:
          continue
        let column = playerColumn[vertex]
        let row = playerRow[vertex]
        var belowLeft: seq[int] = @[]
        var belowRight: seq[int] = @[]
        var sameRight: seq[int] = @[]
        var aboveRight: seq[int] = @[]
        var aboveLeft: seq[int] = @[]
        var sameLeft: seq[int] = @[]
        for other in adjacency[vertex]:
          if playerRow[other] < row:
            if playerColumn[other] < column: belowLeft.add other
            else: belowRight.add other
          elif playerRow[other] > row:
            if playerColumn[other] < column: aboveLeft.add other
            else: aboveRight.add other
          else:
            if playerColumn[other] < column: sameLeft.add other
            else: sameRight.add other
        belowLeft = sorted(belowLeft, proc(first, second: int): int = byColumnAscending(playerColumn, first, second))
        aboveLeft = sorted(aboveLeft, proc(first, second: int): int = byColumnDescending(playerColumn, first, second))
        var angularOrder: seq[int] = @[]
        angularOrder.add belowLeft
        angularOrder.add belowRight
        angularOrder.add sameRight
        angularOrder.add aboveRight
        angularOrder.add aboveLeft
        angularOrder.add sameLeft
        var surroundedByTriangles = true
        for position in 0..<angularOrder.len:
          let following = (position + 1) mod angularOrder.len
          if not hasEdge(adjacency, angularOrder[position], angularOrder[following]):
            surroundedByTriangles = false
            break
        if surroundedByTriangles:
          answer = 4
          break

  outputBuffer.add "Case #"
  outputBuffer.add $caseIndex
  outputBuffer.add ": "
  outputBuffer.add $answer
  outputBuffer.add '\n'
stdout.write outputBuffer
