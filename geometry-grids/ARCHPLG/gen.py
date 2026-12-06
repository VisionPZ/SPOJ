#!/usr/bin/env python3
import os, sys

os.makedirs("in", exist_ok=True)
os.makedirs("out", exist_ok=True)

def solve(in_text):
    with open("/tmp/archplg_in.txt", "w") as f:
        f.write(in_text)
    ret = os.system("build/sol < /tmp/archplg_in.txt > /tmp/archplg_out.txt 2>/dev/null")
    if ret != 0:
        return None
    with open("/tmp/archplg_out.txt") as f:
        return f.read()

def gen_sample():
    inp = ("1\n3\nW1\n8 7\n2\nLindos 4 0\nKamejros 4 7\n3\n2 1 6 2\n2 3 6 4\n2 5 6 6\n"
           "W2\n14 12\n2\nMalia 14 1\nKnossos 1 12\n5\n2 6 10 10\n"
           "11 1 12 6\n8 1 10 5\n11 7 12 9\n3 2 5 4\n"
           "W3\n1 1\n1\nKorkyra 0 0\n0\n2\n"
           "Kamejros W1 Knossos W2 100\nMalia W2 Korkyra W3 100\n"
           "Korkyra W3 Lindos W1\n")
    out = solve(inp)
    if out:
        with open("in/1_sample.txt", "w") as f:
            f.write(inp)
        with open("out/1_sample.out", "w") as f:
            f.write(out)

def gen_simple():
    inp = "1\n1\nX\n10 10\n2\nT1 0 0\nT2 10 10\n0\n1\nT1 X T2 X 10\nT1 X T2 X\n"
    out = solve(inp)
    if out:
        with open("in/2_simple.txt", "w") as f:
            f.write(inp)
        with open("out/2_simple.out", "w") as f:
            f.write(out)

def gen_chain():
    inp = ("1\n3\nA\n10 10\n1\nT1 0 0\n0\nB\n10 10\n2\nT2 0 0\nT3 10 10\n0\n"
           "C\n10 10\n1\nT4 10 10\n0\n"
           "2\nT1 A T2 B 5\nT3 B T4 C 7\nT1 A T4 C\n")
    out = solve(inp)
    if out:
        with open("in/3_chain.txt", "w") as f:
            f.write(inp)
        with open("out/3_chain.out", "w") as f:
            f.write(out)

def gen_single_term():
    inp = "1\n1\nX\n10 10\n1\nT1 5 5\n0\n0\nT1 X T1 X\n"
    out = solve(inp)
    if out:
        with open("in/4_single_term.txt", "w") as f:
            f.write(inp)
        with open("out/4_single_term.out", "w") as f:
            f.write(out)

def gen_multitest():
    inp = ("2\n1\nA\n10 10\n2\nX1 0 0\nX2 10 10\n0\n"
           "1\nX1 A X2 A 10\nX1 A X2 A\n"
           "1\nB\n5 5\n2\nY1 0 0\nY2 5 5\n0\n0\nY1 B Y2 B\n")
    out = solve(inp)
    if out:
        with open("in/5_multitest.txt", "w") as f:
            f.write(inp)
        with open("out/5_multitest.out", "w") as f:
            f.write(out)

def gen_obstacle():
    inp = ("1\n1\nX\n10 10\n2\nT1 0 0\nT2 10 10\n1\n"
           "4 4 6 6\n"
           "1\nT1 X T2 X 5\nT1 X T2 X\n")
    out = solve(inp)
    if out:
        with open("in/6_obstacle.txt", "w") as f:
            f.write(inp)
        with open("out/6_obstacle.out", "w") as f:
            f.write(out)

def gen_edges():
    inp = ("2\n1\nA\n5 5\n1\nTA 0 0\n0\n0\nTA A TA A\n"
           "1\nB\n10 10\n2\nT1 0 0\nT2 10 0\n0\n"
           "1\nT1 B T2 B 3\nT1 B T2 B\n")
    out = solve(inp)
    if out:
        with open("in/7_edges.txt", "w") as f:
            f.write(inp)
        with open("out/7_edges.out", "w") as f:
            f.write(out)

def gen_chain_obstacle():
    inp = ("1\n2\nX\n10 10\n2\nXA 0 0\nXB 5 0\n1\n2 2 8 8\n"
           "Y\n10 10\n2\nYA 0 0\nYB 0 5\n0\n"
           "2\nXA X YA Y 10\nXB X YB Y 10\nXA X YB Y\n")
    out = solve(inp)
    if out:
        with open("in/8_chain_obs.txt", "w") as f:
            f.write(inp)
        with open("out/8_chain_obs.out", "w") as f:
            f.write(out)

if __name__ == "__main__":
    gen_sample()
    gen_simple()
    gen_chain()
    gen_single_term()
    gen_multitest()
    gen_obstacle()
    gen_edges()
    gen_chain_obstacle()