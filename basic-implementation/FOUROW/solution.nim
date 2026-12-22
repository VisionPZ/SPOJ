{.push checks: off.}
{.passC: "-O3".}

const
  OutCap = 1 shl 18
  DirR: array[4, int] = [0, 1, 1, 1]
  DirC: array[4, int] = [1, 0, 1, -1]

var
  inputData = ""
  pos = 0
  totalLen = 0
  outputBuf = newString(OutCap)
  outputLen = 0

proc readInput() =
  var readChunk = newString(65536)
  while true:
    let got = stdin.readBuffer(addr readChunk[0], 65536)
    if got <= 0:
      break
    let prev = inputData.len
    inputData.setLen(prev + got)
    copyMem(addr inputData[prev], addr readChunk[0], got)
  totalLen = inputData.len

proc flushOutput() =
  if outputLen > 0:
    discard stdout.writeBuffer(addr outputBuf[0], outputLen)
    outputLen = 0

proc writeChar(ch: char) =
  if outputLen >= OutCap:
    flushOutput()
  outputBuf[outputLen] = ch
  inc outputLen

proc writeText(text: string) =
  for ch in text:
    writeChar(ch)

proc writeInt(val: int) =
  var digits: array[20, char]
  var count = 0
  var num = val
  if num == 0:
    writeChar('0')
    return
  while num > 0:
    let q = num div 10
    digits[count] = chr(ord('0') + (num - q * 10))
    inc count
    num = q
  while count > 0:
    dec count
    writeChar(digits[count])

proc readFirstInt(): int =
  while pos < totalLen and (inputData[pos] < '0' or inputData[pos] > '9'):
    inc pos
  var val = 0
  while pos < totalLen and inputData[pos] >= '0' and inputData[pos] <= '9':
    val = val * 10 + (ord(inputData[pos]) - ord('0'))
    inc pos
  return val

proc hasFourThrough(board: array[6, array[7, char]], row, col: int, player: char): bool =
  for d in 0..3:
    let dr = DirR[d]
    let dc = DirC[d]
    var count = 1
    var nr = row + dr
    var nc = col + dc
    while nr >= 0 and nr <= 5 and nc >= 0 and nc <= 6 and board[nr][nc] == player:
      inc count
      nr += dr
      nc += dc
    nr = row - dr
    nc = col - dc
    while nr >= 0 and nr <= 5 and nc >= 0 and nc <= 6 and board[nr][nc] == player:
      inc count
      nr -= dr
      nc -= dc
    if count >= 4:
      return true
  return false

proc solveGame(gameNum: int) =
  var board: array[6, array[7, char]]
  var winMark: array[6, array[7, bool]]
  var colHeight: array[7, int]
  for r in 0..5:
    for c in 0..6:
      board[r][c] = ' '
      winMark[r][c] = false
  for c in 0..6:
    colHeight[c] = 0

  var moveCount = 0
  var invalidGame = false
  var winner = ' '
  var turn = 0

  while pos < totalLen and inputData[pos] != '\n':
    let ch = inputData[pos]
    inc pos
    if ch >= '1' and ch <= '7':
      let col = ord(ch) - ord('1')
      if invalidGame or winner != ' ' or colHeight[col] >= 6:
        invalidGame = true
      else:
        let row = colHeight[col]
        let player = if (turn and 1) == 0: 'x' else: 'o'
        board[row][col] = player
        inc colHeight[col]
        inc moveCount
        inc turn
        if hasFourThrough(board, row, col, player):
          winner = player

  if pos < totalLen and inputData[pos] == '\n':
    inc pos

  writeText("Game #")
  writeInt(gameNum)
  if invalidGame:
    writeText(" is invalid.\n")
  elif winner != ' ':
    if winner == 'x':
      writeText(" is over. The first player won.\n")
    else:
      writeText(" is over. The second player won.\n")
    for r in 0..5:
      for c in 0..6:
        if board[r][c] == winner:
          for d in 0..3:
            let dr = DirR[d]
            let dc = DirC[d]
            let endR = r + 3 * dr
            let endC = c + 3 * dc
            if endR >= 0 and endR <= 5 and endC >= 0 and endC <= 6:
              if board[r + dr][c + dc] == winner and
                 board[r + 2 * dr][c + 2 * dc] == winner and
                 board[endR][endC] == winner:
                winMark[r][c] = true
                winMark[r + dr][c + dc] = true
                winMark[r + 2 * dr][c + 2 * dc] = true
                winMark[endR][endC] = true
    writeText("-------\n")
    let upperMark = if winner == 'x': 'X' else: 'O'
    for r in countdown(5, 0):
      var emptyRow = true
      for c in 0..6:
        if board[r][c] != ' ':
          emptyRow = false
          break
      if not emptyRow:
        for c in 0..6:
          if winMark[r][c]:
            writeChar(upperMark)
          else:
            writeChar(board[r][c])
        writeChar('\n')
    writeText("-------\n")
  elif moveCount == 42:
    writeText(" is over. There is no winner.\n")
  else:
    writeText(" is not over, yet.\n")

proc main() =
  readInput()
  let testCount = readFirstInt()
  for tc in 1..testCount:
    while pos < totalLen and inputData[pos] != '#':
      inc pos
    var gameNum = tc
    if pos < totalLen and inputData[pos] == '#':
      inc pos
      while pos < totalLen and (inputData[pos] == ' ' or inputData[pos] == '\t'):
        inc pos
      if pos < totalLen and inputData[pos] >= '0' and inputData[pos] <= '9':
        gameNum = 0
        while pos < totalLen and inputData[pos] >= '0' and inputData[pos] <= '9':
          gameNum = gameNum * 10 + (ord(inputData[pos]) - ord('0'))
          inc pos
    while pos < totalLen and inputData[pos] != ':':
      inc pos
    if pos < totalLen and inputData[pos] == ':':
      inc pos
    solveGame(gameNum)
  flushOutput()

main()
