#!/usr/bin/env python3
import os
import random

os.makedirs("in", exist_ok=True)
os.makedirs("out", exist_ok=True)

def hasWon(board, player):
    for i0, i1, i2 in [
        (0,1,2),(3,4,5),(6,7,8),
        (0,3,6),(1,4,7),(2,5,8),
        (0,4,8),(2,4,6)
    ]:
        if board[i0] == player and board[i1] == player and board[i2] == player:
            return True
    return False

def isValid(board):
    xCount = board.count('X')
    oCount = board.count('O')
    if oCount > xCount or xCount - oCount > 1:
        return False
    xWins = hasWon(board, 'X')
    oWins = hasWon(board, 'O')
    if xWins and oWins:
        return False
    if xWins and xCount != oCount + 1:
        return False
    if oWins and xCount != oCount:
        return False
    if not xWins and not oWins and xCount + oCount != 9:
        return False
    return True

def stringToBoard(s):
    out = []
    for i in range(3):
        out.append(list(s[i*3:(i+1)*3]))
    return out

def boardToString(b):
    return ''.join(''.join(row) for row in b)

def generateAllValid():
    results = []
    def recurse(board, turn):
        bStr = boardToString(board)
        if hasWon(bStr, 'X') or hasWon(bStr, 'O') or all(c != '.' for row in board for c in row):
            if isValid(bStr):
                results.append(bStr)
            return
        for r in range(3):
            for c in range(3):
                if board[r][c] == '.':
                    board[r][c] = 'X' if turn == 0 else 'O'
                    recurse(board, 1 - turn)
                    board[r][c] = '.'
    recurse(stringToBoard('.........'), 0)
    unique = list(set(results))
    unique.sort()
    return unique

allValid = generateAllValid()
random.seed(42)

testCases = []

sampleInput = [
    "XXXOO.XXX",
    "XOXOXOXOX",
    "OXOXOXOXO",
    "XXOOOXXOX",
    "XO.OX...X",
    ".XXX.XOOO",
    "OOXXXOOXO",
]
sampleExpected = []
for s in sampleInput:
    sampleExpected.append("valid" if isValid(s) else "invalid")

writeCases = []
writeCases.append((sampleInput, sampleExpected, "1_sample"))

edgeInput = []
edgeExpected = []
edgeInput.append("XXXOOO...")
edgeExpected.append("invalid")
edgeInput.append("OOO......")
edgeExpected.append("invalid")
edgeInput.append("XXXO.....")
edgeExpected.append("invalid")
edgeInput.append("XOXOXOXOX")
edgeExpected.append("valid")
edgeInput.append("XXXO.....")
edgeExpected.append("invalid")
edgeInput.append(allValid[-1] if allValid else "XXXO.....")
edgeExpected.append("valid" if isValid(edgeInput[-1]) else "invalid")
oWinBoards = [b for b in allValid if hasWon(b, 'O')]
if oWinBoards:
    edgeInput.append(oWinBoards[0])
    edgeExpected.append("valid")
drawBoards = [b for b in allValid if not hasWon(b, 'X') and not hasWon(b, 'O')]
if drawBoards:
    edgeInput.append(drawBoards[0])
    edgeExpected.append("valid")
edgeInput.append("XXX......")
edgeExpected.append("valid")
edgeInput.append("O..O..O..")
edgeExpected.append("invalid")
edgeInput.append("XO.XO.O..")
edgeExpected.append("invalid")
validWithXWin = [b for b in allValid if hasWon(b, 'X')]
if validWithXWin:
    edgeInput.append(validWithXWin[0])
    edgeExpected.append("valid")
for i in range(len(edgeInput)):
    computed = "valid" if isValid(edgeInput[i]) else "invalid"
    if computed != edgeExpected[i]:
        edgeExpected[i] = computed
writeCases.append((edgeInput, edgeExpected, "2_edges"))

randomValid = random.sample(allValid, min(50, len(allValid)))
randomInvalid = []
chars = ['.', 'X', 'O']
while len(randomInvalid) < 50:
    s = ''.join(random.choice(chars) for _ in range(9))
    if not isValid(s):
        randomInvalid.append(s)
wideInput = randomValid + randomInvalid
random.shuffle(wideInput)
wideExpected = ["valid" if isValid(s) else "invalid" for s in wideInput]
writeCases.append((wideInput, wideExpected, "3_wide"))

randomBoards = []
for _ in range(100):
    s = ''.join(random.choice(chars) for _ in range(9))
    randomBoards.append(s)
randomExpected = ["valid" if isValid(s) else "invalid" for s in randomBoards]
writeCases.append((randomBoards, randomExpected, "4_random"))

ioInput = []
for _ in range(1000):
    s = ''.join(random.choice(chars) for _ in range(9))
    ioInput.append(s)
ioExpected = ["valid" if isValid(s) else "invalid" for s in ioInput]
writeCases.append((ioInput, ioExpected, "5_io"))

for inputList, expectedList, name in writeCases:
    with open(f"in/{name}.txt", "w") as f:
        for s in inputList:
            f.write(s + "\n")
    with open(f"out/{name}.out", "w") as f:
        for v in expectedList:
            f.write(v + "\n")
    print(f"  {name}: {len(inputList)} cases")