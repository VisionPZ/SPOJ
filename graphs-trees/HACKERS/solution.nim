{.push checks: off.}
{.passC: "-O3".}

import algorithm

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18

type
  Link = tuple[access, firstEnd, secondEnd: int]
  TreeLink = tuple[node, access: int]

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9') and data[pos] != '-':
    pos += 1
  var sign = 1
  if pos < data.len and data[pos] == '-':
    sign = -1
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  return sign * value

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

var parent: seq[int]

proc findRoot(node: int): int =
  var root = node
  while parent[root] != root:
    root = parent[root]
  var current = node
  while parent[current] != root:
    let nextNode = parent[current]
    parent[current] = root
    current = nextNode
  return root

proc compareLink(first: Link, second: Link): int =
  if first.access < second.access:
    return -1
  if first.access > second.access:
    return 1
  return 0

var treeAdj: seq[seq[TreeLink]]
var depth: seq[int]
var upTable: seq[seq[int]]
var maxTable: seq[seq[int]]
var logLevels: int

proc pathMaximum(first, second: int): int =
  var high = first
  var low = second
  if depth[high] < depth[low]:
    let swapNode = high
    high = low
    low = swapNode
  result = 0
  var difference = depth[high] - depth[low]
  var level = 0
  while difference > 0:
    if (difference and 1) == 1:
      if maxTable[level][high] > result:
        result = maxTable[level][high]
      high = upTable[level][high]
    difference = difference shr 1
    level += 1
  if high == low:
    return result
  var levelDown = logLevels - 1
  while levelDown >= 0:
    if upTable[levelDown][high] != upTable[levelDown][low]:
      if maxTable[levelDown][high] > result:
        result = maxTable[levelDown][high]
      if maxTable[levelDown][low] > result:
        result = maxTable[levelDown][low]
      high = upTable[levelDown][high]
      low = upTable[levelDown][low]
    levelDown -= 1
  if maxTable[0][high] > result:
    result = maxTable[0][high]
  if maxTable[0][low] > result:
    result = maxTable[0][low]
  return result

while true:
  let computerCount = nextInt(inputData, scanPos)
  let linkCount = nextInt(inputData, scanPos)
  let hackerCount = nextInt(inputData, scanPos)
  if computerCount < 2:
    break
  var links = newSeq[Link](linkCount)
  for index in 0..<linkCount:
    let firstEnd = nextInt(inputData, scanPos)
    let secondEnd = nextInt(inputData, scanPos)
    let access = nextInt(inputData, scanPos)
    links[index] = (access, firstEnd, secondEnd)
  sort(links, compareLink)
  parent = newSeq[int](computerCount + 1)
  for node in 1..computerCount:
    parent[node] = node
  treeAdj = newSeq[seq[TreeLink]](computerCount + 1)
  var joined = 0
  for index in 0..<linkCount:
    let rootFirst = findRoot(links[index].firstEnd)
    let rootSecond = findRoot(links[index].secondEnd)
    if rootFirst != rootSecond:
      parent[rootFirst] = rootSecond
      treeAdj[links[index].firstEnd].add((links[index].secondEnd, links[index].access))
      treeAdj[links[index].secondEnd].add((links[index].firstEnd, links[index].access))
      joined += 1
      if joined == computerCount - 1:
        break
  logLevels = 1
  while (1 shl logLevels) <= computerCount:
    logLevels += 1
  depth = newSeq[int](computerCount + 1)
  upTable = newSeq[seq[int]](logLevels)
  maxTable = newSeq[seq[int]](logLevels)
  for level in 0..<logLevels:
    upTable[level] = newSeq[int](computerCount + 1)
    maxTable[level] = newSeq[int](computerCount + 1)
  var visited = newSeq[bool](computerCount + 1)
  var queue = newSeq[int](computerCount)
  var head = 0
  var tail = 0
  visited[1] = true
  upTable[0][1] = 1
  queue[tail] = 1
  tail += 1
  while head < tail:
    let node = queue[head]
    head += 1
    for treeLink in treeAdj[node]:
      if not visited[treeLink.node]:
        visited[treeLink.node] = true
        depth[treeLink.node] = depth[node] + 1
        upTable[0][treeLink.node] = node
        maxTable[0][treeLink.node] = treeLink.access
        queue[tail] = treeLink.node
        tail += 1
  for level in 1..<logLevels:
    for node in 1..computerCount:
      let middle = upTable[level - 1][node]
      upTable[level][node] = upTable[level - 1][middle]
      var best = maxTable[level - 1][node]
      if maxTable[level - 1][middle] > best:
        best = maxTable[level - 1][middle]
      maxTable[level][node] = best
  for index in 0..<hackerCount:
    let source = nextInt(inputData, scanPos)
    let target = nextInt(inputData, scanPos)
    if index > 0:
      appendOutput(" ")
    appendOutput($pathMaximum(source, target))
  appendOutput("\n")

stdout.write outputBuffer
outputBuffer.setLen 0
