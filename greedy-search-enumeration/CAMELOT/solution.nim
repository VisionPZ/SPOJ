{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 18
const boardSlots = 16

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var counts: array[11, int]
var bufferSize = 0

proc reducePairs() =
  for v in 1..5:
    let w = 10 - v
    if v == w:
      counts[v] = counts[v] mod 2
    else:
      let mn = min(counts[v], counts[w])
      counts[v] -= mn
      counts[w] -= mn
  counts[10] = 0
  bufferSize = 0
  for v in 1..10:
    bufferSize += counts[v]

proc cardValue(c: char): int =
  if c == '0': 10
  elif c == 'A': 1
  elif c == 'J': 11
  elif c == 'Q': 12
  elif c == 'K': 13
  else: int(c) - 48

proc isCardChar(c: char): bool =
  c in {'0'..'9'} or c == 'A' or c == 'J' or c == 'Q' or c == 'K'

proc solve(deck: string): bool =
  for v in 1..10:
    counts[v] = 0
  bufferSize = 0
  var jqk = 0
  for i in 0..<deck.len:
    let card = cardValue(deck[i])
    let capacity = boardSlots - jqk
    if bufferSize >= capacity:
      reducePairs()
      if bufferSize >= capacity:
        return false
    if card >= 11:
      jqk += 1
    else:
      counts[card] += 1
      bufferSize += 1
  reducePairs()
  bufferSize == 0

var outputBuffer = ""

proc appendOutput(c: char) =
  outputBuffer.add c
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

var deck = ""
var finished = false
for i in 0..<inputData.len:
  if finished:
    break
  let ch = inputData[i]
  if ch == '*':
    finished = true
  elif ch == '\n':
    if deck.len > 0:
      appendOutput(if solve(deck): 'Y' else: 'N')
      appendOutput('\n')
      deck = ""
  elif isCardChar(ch):
    deck.add ch
if deck.len > 0:
  appendOutput(if solve(deck): 'Y' else: 'N')
  appendOutput('\n')

stdout.write outputBuffer
outputBuffer.setLen 0
