#!/usr/bin/env python3
import os
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent
INF = 1 << 60


def minPlusMul(A, B):
    N = len(A)
    C = [[INF] * N for _ in range(N)]
    for i in range(N):
        for k in range(N):
            if A[i][k] >= INF:
                continue
            for j in range(N):
                val = A[i][k] + B[k][j]
                if val < C[i][j]:
                    C[i][j] = val
    return C


def minPlusPow(A, exp):
    cur = [row[:] for row in A]
    result = None
    while exp:
        if exp & 1:
            if result is None:
                result = [row[:] for row in cur]
            else:
                result = minPlusMul(result, cur)
        cur = minPlusMul(cur, cur)
        exp >>= 1
    return result


def floydWarshall(FW):
    N = len(FW)
    dist = [row[:] for row in FW]
    for k in range(N):
        dk = dist[k]
        for i in range(N):
            dik = dist[i][k]
            if dik >= INF:
                continue
            di = dist[i]
            for j in range(N):
                val = dik + dk[j]
                if val < di[j]:
                    di[j] = val
    return dist


def oracle(text):
    tokens = [int(v) for v in text.split()]
    pos = 0
    T = tokens[pos]
    pos += 1
    resultLines = []
    caseNum = 1
    for _ in range(T):
        K = tokens[pos]
        pos += 1
        N = tokens[pos]
        pos += 1
        mat = []
        for i in range(N):
            row = []
            for j in range(N):
                row.append(tokens[pos])
                pos += 1
            mat.append(row)

        if K == 0:
            matAns = [row[:] for row in mat]
        else:
            matPower = minPlusPow(mat, K)
            fw = [row[:] for row in mat]
            for i in range(N):
                fw[i][i] = 0
            fw = floydWarshall(fw)
            matAns = minPlusMul(matPower, fw)

        resultLines.append("Region #%d:" % caseNum)
        for i in range(N):
            resultLines.append(" ".join(str(matAns[i][j]) for j in range(N)))
        resultLines.append("")
        caseNum += 1
    joined = "\n".join(resultLines)
    if joined.endswith("\n"):
        return joined + "\n"
    return joined + "\n"


def write(name, text):
    (ROOT / "in" / (name + ".txt")).write_text(text)
    (ROOT / "out" / (name + ".out")).write_text(oracle(text))


def build():
    write("2_edges", "1\n1 1\n5\n")
    write("2a_edges", "1\n5 2\n0 3\n7 0\n")
    write("2b_edges", "1\n2 3\n0 10 20\n10 0 30\n20 30 0\n")
    rng = random.Random(20261201)
    K = 50
    N = 10
    lines = ["1"]
    lines.append("%d %d" % (K, N))
    for i in range(N):
        row = [str(rng.randint(1, 100)) for _ in range(N)]
        lines.append(" ".join(row))
    write("3_wide", "\n".join(lines) + "\n")

    rng2 = random.Random(20261201)
    T = 10
    caseLines = [str(T)]
    for _ in range(T):
        N = rng2.randint(2, 8)
        K = rng2.randint(1, 20)
        caseLines.append("%d %d" % (K, N))
        for i in range(N):
            row = [str(rng2.randint(1, 100)) for _ in range(N)]
            caseLines.append(" ".join(row))
    write("4_random", "\n".join(caseLines) + "\n")

    write("5_io", "1\n1000000000 2\n1 2\n3 4\n")


os.makedirs(str(ROOT / "in"), exist_ok=True)
os.makedirs(str(ROOT / "out"), exist_ok=True)
SAMPLE = """1
3 2
10 5
5 10
"""
write("1_sample", SAMPLE)
build()