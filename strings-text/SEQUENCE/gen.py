#!/usr/bin/env python3
import os
import random
import sys
os.makedirs("in", exist_ok=True)
os.makedirs("out", exist_ok=True)
def analyze(text):
    cleaned = []
    current = []
    for ch in text:
        if ch.isalpha():
            current.append(ch.upper())
        else:
            if current:
                cleaned.append(''.join(current))
                current = []
    if current:
        cleaned.append(''.join(current))
    from collections import defaultdict
    counts = defaultdict(lambda: defaultdict(int))
    for block in cleaned:
        blen = len(block)
        for l in range(1, 6):
            if blen >= l:
                for i in range(blen - l + 1):
                    counts[l][block[i:i+l]] += 1
    lines = []
    for l in range(1, 6):
        groups = defaultdict(list)
        for seq, freq in counts[l].items():
            groups[freq].append(seq)
        for g in groups.values():
            g.sort()
        freqs = sorted(groups.keys(), reverse=True)
        lines.append("Analysis for Letter Sequences of Length " + str(l))
        lines.append("-" * 41)
        limit = min(5, len(freqs))
        for fi in range(limit):
            seqs_str = ','.join(groups[freqs[fi]])
            lines.append("Frequency = " + str(freqs[fi]) + ", Sequence(s) = (" + seqs_str + ")")
        if l < 5:
            lines.append("")
    lines.append("")
    return '\n'.join(lines)
text = "Peter Piper Picks Pickles!"
result = analyze(text)
with open("in/1_sample.txt", "w") as f:
    f.write(text)
with open("out/1_sample.out", "w") as f:
    f.write(result)
paras = "Cryptographic analysis makes extensive use of the frequency with which letters and letter sequences occur in a language. If an encrypted text is known to be in English, for example, a great deal can be learned from the fact that the letters E, L, N, R, S, and T are the most common ones used in written English. Even more can be learned if common letter pairs, triplets, etc. are known.\n\nFor this problem you are to write a program which accepts as input a text file of unspecified length and performs letter sequence analysis on the text. The program will report the five most frequent letter sequences for each set of sequences from one to five letters. That is it will report the individual characters which occur with the five highest frequencies, the pairs of characters which occur with the five highest frequencies, and so on up to the letter sequences of five characters which occur with the five highest frequencies.\n\nThe program should consider contiguous sequences of alphabetic characters only, and case should be ignored (e.g. an 'a' is the same as an 'A'). A report should be produced using the format shown in the example at the end of this problem description. For each sequence length from one to five, the report should list the sequences in descending order of frequency. If there are several sequences with the same frequency then all sequences should be listed in alphabetical order as shown (list all sequences in upper case). Finally, if there are less than five distinct frequencies for a particular sequence length, simply report as many distinct frequency lists as possible."
result2 = analyze(paras)
with open("in/2_sample.txt", "w") as f:
    f.write(paras)
with open("out/2_sample.out", "w") as f:
    f.write(result2)
empty_result = analyze("")
with open("out/3_edge_empty.out", "w") as f:
    f.write(empty_result)
open("in/3_edge_empty.txt", "w").close()

random.seed(42)
alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
for test_name in ["3_edges", "4_random", "5_io"]:
    if test_name == "3_edges":
        texts = []
        texts.append("A")
        texts.append("AA")
        texts.append("ABCDE")
        texts.append("12345")
        texts.append("")
        texts.append("Z")
        texts.append("XY" * 10)
        texts.append("A long line without numbers")
        full = '\n'.join(texts)
    elif test_name == "4_random":
        chars = alphabet + " \n.,!?"
        lines = []
        for _ in range(20):
            line_len = random.randint(10, 200)
            line = ''.join(random.choice(chars) for _ in range(line_len))
            lines.append(line)
        full = '\n'.join(lines)
    else:
        chars = alphabet + " \n,."
        lines = []
        total_chars = 0
        while total_chars < 5000:
            line_len = random.randint(50, 200)
            line = ''.join(random.choice(chars) for _ in range(line_len))
            lines.append(line)
            total_chars += line_len + 1
        full = '\n'.join(lines)
    result = analyze(full)
    outfile = "out/" + test_name + ".out"
    with open("in/" + test_name + ".txt", "w") as f:
        f.write(full)
    with open(outfile, "w") as f:
        f.write(result)
    size = os.path.getsize(outfile)
    print(test_name + ": input " + str(len(full)) + " bytes, output " + str(size) + " bytes")