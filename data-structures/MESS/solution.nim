{.push checks: off, stackTrace: off, lineTrace: off, assertions: off.}
{.passC: "-O3".}

import strutils

const sciperSpan = 1000000

var studentSlot = newSeq[int](sciperSpan)
var studentCount = 0

var sectionParent: seq[int] = @[]
var sectionSize: seq[int] = @[]
var sectionName: seq[string] = @[]

var semesterParent: seq[int] = @[]
var semesterSize: seq[int] = @[]
var semesterNumber: seq[int] = @[]

proc registerStudent(sciper: int): int =
  if studentSlot[sciper] != 0:
    return studentSlot[sciper] - 1
  let index = studentCount
  studentSlot[sciper] = index + 1
  inc studentCount
  sectionParent.add index
  sectionSize.add 1
  sectionName.add ""
  semesterParent.add index
  semesterSize.add 1
  semesterNumber.add 0
  index

proc findRoot(parent: var seq[int], node: int): int =
  var root = node
  while parent[root] != root:
    root = parent[root]
  var walk = node
  while parent[walk] != walk:
    let step = parent[walk]
    parent[walk] = root
    walk = step
  root

proc joinGroups(parent: var seq[int], size: var seq[int], leftNode: int, rightNode: int): int =
  var leftRoot = findRoot(parent, leftNode)
  var rightRoot = findRoot(parent, rightNode)
  if leftRoot == rightRoot:
    return leftRoot
  if size[leftRoot] < size[rightRoot]:
    let swapRoot = leftRoot
    leftRoot = rightRoot
    rightRoot = swapRoot
  parent[rightRoot] = leftRoot
  size[leftRoot] += size[rightRoot]
  leftRoot

proc joinSection(leftIndex: int, rightIndex: int) =
  let leftRoot = findRoot(sectionParent, leftIndex)
  let rightRoot = findRoot(sectionParent, rightIndex)
  if leftRoot == rightRoot:
    return
  let leftName = sectionName[leftRoot]
  let rightName = sectionName[rightRoot]
  let keptName = if leftName.len > 0: leftName else: rightName
  let mergedRoot = joinGroups(sectionParent, sectionSize, leftRoot, rightRoot)
  sectionName[mergedRoot] = keptName

proc joinSemester(leftIndex: int, rightIndex: int) =
  let leftRoot = findRoot(semesterParent, leftIndex)
  let rightRoot = findRoot(semesterParent, rightIndex)
  if leftRoot == rightRoot:
    return
  let leftNumber = semesterNumber[leftRoot]
  let rightNumber = semesterNumber[rightRoot]
  let keptNumber = if leftNumber != 0: leftNumber else: rightNumber
  let mergedRoot = joinGroups(semesterParent, semesterSize, leftRoot, rightRoot)
  semesterNumber[mergedRoot] = keptNumber

proc sectionRelation(leftIndex: int, rightIndex: int): int =
  let leftRoot = findRoot(sectionParent, leftIndex)
  let rightRoot = findRoot(sectionParent, rightIndex)
  if leftRoot == rightRoot:
    return 0
  let leftName = sectionName[leftRoot]
  let rightName = sectionName[rightRoot]
  if leftName.len > 0 and rightName.len > 0:
    if leftName == rightName:
      return 0
    return 1
  2

proc semesterRelation(leftIndex: int, rightIndex: int): int =
  let leftRoot = findRoot(semesterParent, leftIndex)
  let rightRoot = findRoot(semesterParent, rightIndex)
  if leftRoot == rightRoot:
    return 0
  let leftNumber = semesterNumber[leftRoot]
  let rightNumber = semesterNumber[rightRoot]
  if leftNumber != 0 and rightNumber != 0:
    if leftNumber == rightNumber:
      return 0
    return 1
  2

var inputLine = ""
var outputBuffer = ""

while readLine(stdin, inputLine):
  let fields = inputLine.splitWhitespace()
  if fields.len == 0:
    continue
  if fields[0] == "END":
    break
  if fields[0] == "!":
    if fields[2] == "studies":
      let index = registerStudent(parseInt(fields[1]))
      let root = findRoot(sectionParent, index)
      if sectionName[root].len == 0:
        sectionName[root] = fields[3]
    elif fields[2] == "enters":
      let index = registerStudent(parseInt(fields[1]))
      let root = findRoot(semesterParent, index)
      if semesterNumber[root] == 0:
        semesterNumber[root] = parseInt(fields[4])
    else:
      let leftIndex = registerStudent(parseInt(fields[1]))
      let rightIndex = registerStudent(parseInt(fields[3]))
      var tail = ""
      for position in 4 ..< fields.len:
        tail.add fields[position]
        tail.add ' '
      if tail.contains("chose"):
        joinSection(leftIndex, rightIndex)
      elif tail.contains("semester"):
        joinSemester(leftIndex, rightIndex)
      else:
        joinSection(leftIndex, rightIndex)
        joinSemester(leftIndex, rightIndex)
  else:
    if fields[1] == "What":
      let idText = fields[3]
      let index = registerStudent(parseInt(idText))
      let root = findRoot(sectionParent, index)
      if sectionName[root].len > 0:
        outputBuffer.add idText
        outputBuffer.add " studies "
        outputBuffer.add sectionName[root]
        outputBuffer.add '\n'
      else:
        outputBuffer.add "Sorry, I have no clue yet\n"
    elif fields[1] == "Which":
      let idText = fields[4]
      let index = registerStudent(parseInt(idText))
      let root = findRoot(semesterParent, index)
      if semesterNumber[root] != 0:
        outputBuffer.add idText
        outputBuffer.add " enters semester "
        outputBuffer.add $semesterNumber[root]
        outputBuffer.add '\n'
      else:
        outputBuffer.add "Sorry, I have no clue yet\n"
    else:
      let leftText = fields[2]
      let rightText = fields[4]
      let leftIndex = registerStudent(parseInt(leftText))
      let rightIndex = registerStudent(parseInt(rightText))
      let sectionState = sectionRelation(leftIndex, rightIndex)
      let semesterState = semesterRelation(leftIndex, rightIndex)
      if sectionState == 0 and semesterState == 0:
        outputBuffer.add "Yes, "
        outputBuffer.add leftText
        outputBuffer.add " and "
        outputBuffer.add rightText
        outputBuffer.add " are classmates\n"
      elif sectionState == 1 or semesterState == 1:
        outputBuffer.add "No, this is not possible\n"
      elif sectionState == 0:
        outputBuffer.add "Possible, given that "
        outputBuffer.add leftText
        outputBuffer.add " and "
        outputBuffer.add rightText
        outputBuffer.add " study the same subject\n"
      elif semesterState == 0:
        outputBuffer.add "Possible, given that "
        outputBuffer.add leftText
        outputBuffer.add " and "
        outputBuffer.add rightText
        outputBuffer.add " are in the same semester\n"
      else:
        outputBuffer.add "Sorry, I have no clue yet\n"

stdout.write outputBuffer
