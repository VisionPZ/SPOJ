#!/usr/bin/env python3
import os
import random

os.makedirs("in", exist_ok=True)
os.makedirs("out", exist_ok=True)

def encrypt(s, k1, k2, k3):
    n = len(s)
    out = [''] * n
    groups = {}
    for i, ch in enumerate(s):
        if 'a' <= ch <= 'i':
            g = 0
        elif 'j' <= ch <= 'r':
            g = 1
        else:
            g = 2
        groups.setdefault(g, []).append(i)
    keys = {0: k1, 1: k2, 2: k3}
    for g, positions in groups.items():
        k = keys[g] % len(positions)
        npos = len(positions)
        for idx, pos in enumerate(positions):
            destIdx = (idx - k + npos) % npos
            out[positions[destIdx]] = s[pos]
    return ''.join(out)

def decrypt(s, k1, k2, k3):
    n = len(s)
    out = [''] * n
    for i, ch in enumerate(s):
        if 'a' <= ch <= 'i':
            gk = k1
        elif 'j' <= ch <= 'r':
            gk = k2
        else:
            gk = k3
        j = i
        cnt = 0
        while cnt < gk:
            j = (j + 1) % n
            nc = s[j]
            same = False
            if 'a' <= ch <= 'i' and 'a' <= nc <= 'i':
                same = True
            elif 'j' <= ch <= 'r' and 'j' <= nc <= 'r':
                same = True
            elif not ('a' <= ch <= 'i') and not ('j' <= ch <= 'r') and (('s' <= nc <= 'z') or nc == '_'):
                same = True
            if same:
                cnt += 1
        out[j] = ch
    return ''.join(out)

def oracle(s, k1, k2, k3):
    return decrypt(s, k1, k2, k3)

def gen_case(seed_prefix):
    letters = [chr(ord('a') + i) for i in range(26)]
    chars = letters + ['_']
    n = random.randint(1, 80)
    msg = ''.join(random.choice(chars) for _ in range(n))
    k1 = random.randint(1, 100)
    k2 = random.randint(1, 100)
    k3 = random.randint(1, 100)
    enc = encrypt(msg, k1, k2, k3)
    dec = oracle(enc, k1, k2, k3)
    return k1, k2, k3, enc, dec

cases = []

cases.append({
    "name": "1_sample",
    "k1": 2, "k2": 3, "k3": 1,
    "enc": "_icuo_bfnwhoq_kxert",
    "dec": "the_quick_brown_fox"
})
cases.append({
    "name": "1_sample",
    "k1": 1, "k2": 1, "k3": 1,
    "enc": "bcalmkyzx",
    "dec": "abcklmxyz"
})
cases.append({
    "name": "1_sample",
    "k1": 3, "k2": 7, "k3": 4,
    "enc": "wcb_mxfep_dorul_eov_qtkrhe_ozany_dgtoh_u_eji",
    "dec": "the_quick_brown_fox_jumped_over_the_lazy_dog"
})
cases.append({
    "name": "1_sample",
    "k1": 2, "k2": 4, "k3": 3,
    "enc": "cjvdksaltbmu",
    "dec": "ajsbktcludmv"
})

random.seed(42)
for g, letter, key in [(0, 'a', 5), (1, 'j', 7), (2, 's', 3), (2, '_', 9)]:
    enc = letter
    dec = letter
    cases.append({"name": "2_edges", "k1": key if g==0 else 1, "k2": key if g==1 else 1, "k3": key if g==2 else 1, "enc": enc, "dec": dec})

cases.append({"name": "2_edges", "k1": 100, "k2": 100, "k3": 100, "enc": encrypt("abcdefghijklmnopqrstuvwxyz_", 100, 100, 100), "dec": "abcdefghijklmnopqrstuvwxyz_"})

cases.append({"name": "2_edges", "k1": 2, "k2": 1, "k3": 1, "enc": encrypt("ab", 2, 1, 1), "dec": "ab"})

chars = [chr(ord('a') + i) for i in range(26)] + ['_']
long1 = ''.join(chr(ord('a') + (i % 9)) for i in range(80))
random.seed(123)
cases.append({"name": "3_wide", "k1": 13, "k2": 17, "k3": 11, "enc": encrypt(long1, 13, 17, 11), "dec": long1})

long2 = ''.join(chr(ord('j') + (i % 9)) for i in range(80))
cases.append({"name": "3_wide", "k1": 13, "k2": 17, "k3": 11, "enc": encrypt(long2, 13, 17, 11), "dec": long2})

all_chars = [chr(ord('a') + i) for i in range(26)] + ['_']
long3 = ''.join(random.choice(all_chars) for _ in range(80))
cases.append({"name": "3_wide", "k1": 99, "k2": 37, "k3": 64, "enc": encrypt(long3, 99, 37, 64), "dec": long3})

random.seed(42)
for i in range(10):
    name = "4_random"
    if i == 0:
        name = "4_random"
    k1, k2, k3, enc, dec = gen_case(f"rand_{i}")
    cases.append({"name": name, "k1": k1, "k2": k2, "k3": k3, "enc": enc, "dec": dec})

random.seed(99)
single_letter_test = ["a", "j", "s", "_", "z", "i", "r"]
for letter in single_letter_test:
    cases.append({"name": "5_io", "k1": 1, "k2": 1, "k3": 1, "enc": letter, "dec": letter})

for i in range(100):
    k1, k2, k3, enc, dec = gen_case(f"io_{i}")
    cases.append({"name": "5_io", "k1": k1, "k2": k2, "k3": k3, "enc": enc, "dec": dec})

from collections import OrderedDict
by_group = OrderedDict()
for c in cases:
    g = c["name"]
    if g not in by_group:
        by_group[g] = []
    by_group[g].append(c)

for gname, gcases in by_group.items():
    in_lines = []
    out_lines = []
    for c in gcases:
        in_lines.append(f"{c['k1']} {c['k2']} {c['k3']}")
        in_lines.append(c['enc'])
        out_lines.append(c['dec'])
    in_lines.append("0 0 0")
    in_text = '\n'.join(in_lines) + '\n'
    out_text = '\n'.join(out_lines) + '\n'
    with open(f"in/{gname}.txt", "w") as f:
        f.write(in_text)
    with open(f"out/{gname}.out", "w") as f:
        f.write(out_text)

print(f"Generated {len(cases)} test cases across {len(by_group)} groups.")
for gname, gcases in by_group.items():
    print(f"  {gname}: {len(gcases)} cases")