{.push checks: off.}
{.passC: "-O3".}
import math

const
  MaxPeople = 100
  HashSize = 512
  HashMask = HashSize - 1
  OutBufCap = 1 shl 18
  InfDist = 1e20
  HalfInf = 5e19

var
  inputData: string
  inputLen: int
  cursor: int
  outBuf: array[OutBufCap, char]
  outLen: int
  nameStart: array[MaxPeople, int]
  nameLen: array[MaxPeople, int]
  posX: array[MaxPeople, int64]
  posY: array[MaxPeople, int64]
  hashStamp: array[HashSize, int]
  hashPerson: array[HashSize, int]
  shooterId: array[MaxPeople, int]
  shooterPerson: array[MaxPeople, int]
  beforeCount: array[MaxPeople, int]
  order: array[MaxPeople, int]
  dist: array[MaxPeople * MaxPeople, float64]
  curStamp: int
  shooterCount: int

proc readAllStdin() =
  var cap = 1 shl 20
  inputData = newString(cap)
  var total = 0
  while true:
    if total == cap:
      cap = cap shl 1
      inputData.setLen(cap)
    let got = readBuffer(stdin, addr inputData[total], cap - total)
    if got <= 0:
      break
    total += got
  inputData.setLen(total)
  inputLen = total

proc flushOut() =
  if outLen > 0:
    discard writeBuffer(stdout, addr outBuf[0], outLen)
    outLen = 0

proc writeByte(ch: char) {.inline.} =
  if outLen == OutBufCap:
    flushOut()
  outBuf[outLen] = ch
  inc outLen

proc writeLiteral(text: string) =
  let n = text.len
  if outLen + n > OutBufCap:
    flushOut()
  for idx in 0 ..< n:
    outBuf[outLen] = text[idx]
    inc outLen

proc writeSlice(startPos: int; length: int) =
  if outLen + length > OutBufCap:
    flushOut()
  for idx in 0 ..< length:
    outBuf[outLen] = inputData[startPos + idx]
    inc outLen

proc skipSpaces() {.inline.} =
  while cursor < inputLen and ord(inputData[cursor]) <= 32:
    inc cursor

proc readInt(): int64 =
  skipSpaces()
  var neg = false
  if cursor < inputLen and inputData[cursor] == '-':
    neg = true
    inc cursor
  elif cursor < inputLen and inputData[cursor] == '+':
    inc cursor
  var value: int64 = 0
  while cursor < inputLen:
    let digit = ord(inputData[cursor]) - ord('0')
    if digit < 0 or digit > 9:
      break
    value = value * 10 + int64(digit)
    inc cursor
  if neg: -value else: value

proc readWord(startPos: var int; length: var int) {.inline.} =
  skipSpaces()
  startPos = cursor
  while cursor < inputLen and ord(inputData[cursor]) > 32:
    inc cursor
  length = cursor - startPos

proc sliceHash(startPos: int; length: int): uint32 {.inline.} =
  var h: uint32 = 2166136261'u32
  for idx in 0 ..< length:
    h = (h xor uint32(ord(inputData[startPos + idx]))) * 16777619'u32
  result = h

proc sliceEqual(startA: int; lenA: int; startB: int; lenB: int): bool {.inline.} =
  if lenA != lenB:
    return false
  for idx in 0 ..< lenA:
    if inputData[startA + idx] != inputData[startB + idx]:
      return false
  result = true

proc insertPerson(personIdx: int; startPos: int; length: int) =
  var slot = int(sliceHash(startPos, length) and uint32(HashMask))
  while hashStamp[slot] == curStamp:
    slot = (slot + 1) and HashMask
  hashStamp[slot] = curStamp
  hashPerson[slot] = personIdx

proc findPerson(startPos: int; length: int): int =
  var slot = int(sliceHash(startPos, length) and uint32(HashMask))
  while hashStamp[slot] == curStamp:
    let personIdx = hashPerson[slot]
    if sliceEqual(nameStart[personIdx], nameLen[personIdx], startPos, length):
      return personIdx
    slot = (slot + 1) and HashMask
  result = -1

proc getOrAddShooter(personIdx: int): int =
  result = shooterId[personIdx]
  if result < 0:
    result = shooterCount
    inc shooterCount
    shooterId[personIdx] = result
    shooterPerson[result] = personIdx
    let rowOff = result * MaxPeople
    for idx in 0 ..< result:
      dist[rowOff + idx] = InfDist
      dist[idx * MaxPeople + result] = InfDist
    dist[rowOff + result] = InfDist

proc pointDist(ax, ay, bx, by: int64): float64 {.inline.} =
  let dx = ax - bx
  let dy = ay - by
  sqrt(float64(dx * dx + dy * dy))

proc solveCase() =
  let peopleCount = int(readInt())
  let obsCount = int(readInt())
  inc curStamp
  shooterCount = 0
  for idx in 0 ..< peopleCount:
    var wStart = 0
    var wLen = 0
    readWord(wStart, wLen)
    let x = readInt()
    let y = readInt()
    nameStart[idx] = wStart
    nameLen[idx] = wLen
    posX[idx] = x
    posY[idx] = y
    shooterId[idx] = -1
    insertPerson(idx, wStart, wLen)

  for obsIdx in 0 ..< obsCount:
    var wStart = 0
    var wLen = 0
    readWord(wStart, wLen)
    let witness = findPerson(wStart, wLen)
    readWord(wStart, wLen)
    readWord(wStart, wLen)
    let firstPerson = findPerson(wStart, wLen)
    readWord(wStart, wLen)
    readWord(wStart, wLen)
    readWord(wStart, wLen)
    let secondPerson = findPerson(wStart, wLen)
    let firstShooter = getOrAddShooter(firstPerson)
    let secondShooter = getOrAddShooter(secondPerson)
    let weight = pointDist(posX[witness], posY[witness], posX[secondPerson], posY[secondPerson]) -
                 pointDist(posX[witness], posY[witness], posX[firstPerson], posY[firstPerson])
    let edgeIdx = firstShooter * MaxPeople + secondShooter
    if weight < dist[edgeIdx]:
      dist[edgeIdx] = weight

  var impossible = false
  for pivot in 0 ..< shooterCount:
    let pivotRow = pivot * MaxPeople
    for src in 0 ..< shooterCount:
      let srcRow = src * MaxPeople
      let dSrcPivot = dist[srcRow + pivot]
      if dSrcPivot < HalfInf:
        for dst in 0 ..< shooterCount:
          let dPivotDst = dist[pivotRow + dst]
          if dPivotDst < HalfInf:
            let cand = dSrcPivot + dPivotDst
            let cell = srcRow + dst
            if cand < dist[cell]:
              dist[cell] = cand
        if dist[srcRow + src] <= 0.0:
          impossible = true
          break
    if impossible:
      break

  if impossible:
    writeLiteral("IMPOSSIBLE\n")
    return

  for idx in 0 ..< shooterCount:
    beforeCount[idx] = 0

  var unknown = false
  for a in 0 ..< shooterCount:
    let rowA = a * MaxPeople
    for b in a + 1 ..< shooterCount:
      let aBeforeB = dist[rowA + b] <= 0.0
      let bBeforeA = dist[b * MaxPeople + a] <= 0.0
      if not aBeforeB and not bBeforeA:
        unknown = true
        break
      if aBeforeB:
        inc beforeCount[b]
      else:
        inc beforeCount[a]
    if unknown:
      break

  if unknown:
    writeLiteral("UNKNOWN\n")
    return

  for idx in 0 ..< shooterCount:
    order[beforeCount[idx]] = shooterPerson[idx]

  for idx in 0 ..< shooterCount:
    if idx > 0:
      writeByte(' ')
    let pid = order[idx]
    writeSlice(nameStart[pid], nameLen[pid])
  writeByte('\n')

proc main() =
  readAllStdin()
  cursor = 0
  let caseCount = int(readInt())
  for caseIdx in 0 ..< caseCount:
    solveCase()
  flushOut()

main()
{.pop.}
