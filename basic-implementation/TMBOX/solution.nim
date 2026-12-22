{.push checks: off.}
{.passC: "-O3".}

const
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  noteDa = 0
  noteDi = 1
  noteUm = 2
  noteSh = 3
  symbolCount = 16
  symbolDash = 3
  symbolDish = 7
  symbolUmsh = 11
  symbolShda = 12
  symbolShdi = 13
  symbolShum = 14
  symbolShsh = 15
  symbolDada = 0
  symbolDidi = 5
  ternaryCap = 5
  binaryCap = 6
  maxExtraDa = 494
  maxQueueKey = 4096
  maxQueueLen = 8
  maxStates = 1000
  noteWords: array[4, string] = ["da", "di", "um", "sh"]

var
  outputBuffer: string
  queueToState: array[maxQueueKey, int]
  stateCount: int
  queueLists: array[maxStates, array[binaryCap, int]]
  queueLens: array[maxStates, int]
  stateKinds: array[maxStates, int]
  extraDaCount: array[maxStates, int]
  daFullState: int
  extraDaStates: array[maxExtraDa + 1, int]

proc flushIfFull() =
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc appendState(stateId: int) =
  let hundreds = stateId div 100
  let rem = stateId mod 100
  let tens = rem div 10
  let units = rem mod 10
  outputBuffer.add chr(firstDigitValue + hundreds)
  outputBuffer.add chr(firstDigitValue + tens)
  outputBuffer.add chr(firstDigitValue + units)

proc appendSymbol(symId: int) =
  outputBuffer.add noteWords[symId div 4]
  outputBuffer.add noteWords[symId mod 4]

proc emitRule(fromState: int, readSym: int, toState: int, writeSym: int, moveNote: int) =
  appendState(fromState)
  outputBuffer.add ' '
  appendSymbol(readSym)
  outputBuffer.add ' '
  appendState(toState)
  outputBuffer.add ' '
  appendSymbol(writeSym)
  outputBuffer.add ' '
  outputBuffer.add noteWords[moveNote]
  outputBuffer.add '\n'
  flushIfFull()

proc computeQueueKey(items: array[maxQueueLen, int], itemCount: int): int =
  var key = 0
  for i in 0 ..< itemCount:
    key = key * 4 + (items[i] + 1)
  return key

proc registerQueueState(items: array[maxQueueLen, int], itemCount: int) =
  let key = computeQueueKey(items, itemCount)
  if queueToState[key] >= 0:
    return
  let sid = stateCount
  stateCount += 1
  queueToState[key] = sid
  stateKinds[sid] = 0
  queueLens[sid] = itemCount
  for i in 0 ..< itemCount:
    queueLists[sid][i] = items[i]

proc buildTernary(items: var array[maxQueueLen, int], depth: int) =
  if depth > 0:
    registerQueueState(items, depth)
  if depth == ternaryCap:
    return
  for noteVal in 0 .. 2:
    items[depth] = noteVal
    buildTernary(items, depth + 1)

proc buildBinary(items: var array[maxQueueLen, int], depth: int) =
  if depth > ternaryCap:
    registerQueueState(items, depth)
  if depth == binaryCap:
    return
  items[depth] = noteDa
  buildBinary(items, depth + 1)
  items[depth] = noteUm
  buildBinary(items, depth + 1)

proc isAllNote(items: array[binaryCap, int], itemCount: int, targetNote: int): bool =
  if itemCount == 0:
    return false
  for i in 0 ..< itemCount:
    if items[i] != targetNote:
      return false
  return true

proc normalizeQueue(rawItems: var array[maxQueueLen, int], rawLen: int): int =
  var curLen = rawLen
  while true:
    if curLen <= binaryCap:
      let key = computeQueueKey(rawItems, curLen)
      if queueToState[key] >= 0:
        return queueToState[key]
    var dropPos = -1
    for i in 0 ..< curLen:
      if rawItems[i] == noteDi:
        dropPos = i
        break
    if dropPos < 0:
      dropPos = 0
    for i in dropPos ..< (curLen - 1):
      rawItems[i] = rawItems[i + 1]
    curLen -= 1

proc popFrontState(items: array[binaryCap, int], itemCount: int): int =
  var shifted: array[maxQueueLen, int]
  for i in 1 ..< itemCount:
    shifted[i - 1] = items[i]
  return queueToState[computeQueueKey(shifted, itemCount - 1)]

proc buildAndEmit() =
  for i in 0 ..< maxQueueKey:
    queueToState[i] = -1
  var workItems: array[maxQueueLen, int]
  registerQueueState(workItems, 0)
  buildTernary(workItems, 0)
  buildBinary(workItems, 0)
  for i in 0 ..< binaryCap:
    workItems[i] = noteDa
  daFullState = queueToState[computeQueueKey(workItems, binaryCap)]
  extraDaStates[0] = daFullState
  for extraVal in 1 .. maxExtraDa:
    let sid = stateCount
    stateCount += 1
    stateKinds[sid] = 1
    extraDaCount[sid] = extraVal
    extraDaStates[extraVal] = sid

  emitRule(0, symbolShum, 0, symbolDash, noteUm)
  emitRule(0, symbolShda, 0, symbolUmsh, noteDa)
  emitRule(0, symbolShdi, 0, symbolUmsh, noteDa)
  emitRule(0, symbolDash, 0, symbolUmsh, noteDa)
  emitRule(0, symbolDish, 0, symbolDish, noteDi)
  for firstNote in 0 .. 2:
    for secondNote in 0 .. 2:
      let symId = firstNote * 4 + secondNote
      if firstNote == noteUm:
        emitRule(0, symId, 0, noteSh * 4 + secondNote, noteUm)
      else:
        let writeSym = if symId == symbolDidi: symbolDish else: symbolUmsh
        workItems[0] = secondNote
        let nextState = queueToState[computeQueueKey(workItems, 1)]
        emitRule(0, symId, nextState, writeSym, noteDa)

  for sid in 1 ..< stateCount:
    if stateKinds[sid] != 0:
      continue
    let curLen = queueLens[sid]
    let frontNote = queueLists[sid][0]
    let poppedState = popFrontState(queueLists[sid], curLen)
    if frontNote == noteUm:
      for symId in 0 ..< symbolCount:
        emitRule(sid, symId, poppedState, symId, noteUm)
      continue
    let allDi = isAllNote(queueLists[sid], curLen, noteDi)
    emitRule(sid, symbolShsh, poppedState, symbolShsh, frontNote)
    emitRule(sid, symbolUmsh, poppedState, symbolUmsh, frontNote)
    if allDi:
      emitRule(sid, symbolDish, sid, symbolDish, noteDi)
    else:
      emitRule(sid, symbolDish, poppedState, symbolDish, frontNote)
    for firstNote in 0 .. 2:
      for secondNote in 0 .. 2:
        let symId = firstNote * 4 + secondNote
        if sid == daFullState and symId == symbolDada:
          emitRule(sid, symId, extraDaStates[1], symbolUmsh, noteDa)
        else:
          let writeSym = if allDi and symId == symbolDidi: symbolDish else: symbolUmsh
          var nextLen = 0
          for i in 1 ..< curLen:
            workItems[nextLen] = queueLists[sid][i]
            nextLen += 1
          workItems[nextLen] = firstNote
          nextLen += 1
          workItems[nextLen] = secondNote
          nextLen += 1
          let nextState = normalizeQueue(workItems, nextLen)
          emitRule(sid, symId, nextState, writeSym, noteDa)

  for extraVal in 1 .. maxExtraDa:
    let sid = extraDaStates[extraVal]
    let prevState = extraDaStates[extraVal - 1]
    let nextState = if extraVal < maxExtraDa: extraDaStates[extraVal + 1] else: sid
    emitRule(sid, symbolShsh, prevState, symbolShsh, noteDa)
    emitRule(sid, symbolUmsh, prevState, symbolUmsh, noteDa)
    emitRule(sid, symbolDish, prevState, symbolDish, noteDa)
    emitRule(sid, symbolDada, nextState, symbolUmsh, noteDa)
    for firstNote in 0 .. 2:
      for secondNote in 0 .. 2:
        let symId = firstNote * 4 + secondNote
        if symId == symbolDada:
          continue
        if firstNote == noteDa or secondNote == noteDa:
          emitRule(sid, symId, sid, symbolUmsh, noteDa)
        else:
          emitRule(sid, symId, prevState, symbolUmsh, noteDa)

  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0

buildAndEmit()
