#!/usr/bin/env python3
import sys
tokens = sys.stdin.buffer.read().split()
testCount = int(tokens[0])
outLines = []
tokenPos = 1
for _ in range(testCount):
    pieceCount = int(tokens[tokenPos]); startPlayer = int(tokens[tokenPos + 1])
    tokenPos += 2
    if startPlayer == 0:
        outLines.append("Airborne wins.")
    else:
        outLines.append("Pagfloyd wins.")
sys.stdout.write("\n".join(outLines) + "\n")
