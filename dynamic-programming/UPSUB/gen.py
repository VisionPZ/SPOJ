#!/usr/bin/env python3
import random
import os

random.seed(42)

os.makedirs("in", exist_ok=True)
os.makedirs("out", exist_ok=True)


def lnds_all(input_string):
    n = len(input_string)
    dp = [1] * n
    for i in range(n - 1, -1, -1):
        for j in range(i + 1, n):
            if input_string[j] >= input_string[i]:
                dp[i] = max(dp[i], 1 + dp[j])
    max_len = max(dp) if n > 0 else 0

    result = set()
    cur = []

    def dfs(pos, length, last_char):
        if length == max_len:
            result.add("".join(cur))
            return
        for next_pos in range(pos + 1, n):
            if input_string[next_pos] >= last_char and dp[next_pos] == max_len - length:
                cur.append(input_string[next_pos])
                dfs(next_pos, length + 1, input_string[next_pos])
                cur.pop()

    for start in range(n):
        if dp[start] == max_len:
            cur.append(input_string[start])
            dfs(start, 1, input_string[start])
            cur.pop()

    return sorted(result)


# 1_sample
s = "abcbcbcd"
seqs = lnds_all(s)
with open("in/1_sample.txt", "w") as f:
    f.write("1\n" + s + "\n")
with open("out/1_sample.out", "w") as f:
    for seq in seqs:
        f.write(seq + "\n")
    f.write("\n")

# 2_edges
with open("in/2_edges.txt", "w") as f:
    f.write("6\n")
    test_cases = [
        "a",
        "aa",
        "aaa",
        "cba",
        "abc",
        "abca"
    ]
    for ts in test_cases:
        f.write(ts + "\n")
with open("out/2_edges.out", "w") as f:
    for ts in test_cases:
        seqs = lnds_all(ts)
        for seq in seqs:
            f.write(seq + "\n")
        f.write("\n")

# 3_wide
with open("in/3_wide.txt", "w") as f:
    f.write("2\n")
    f.write("a" * 100 + "\n")
    f.write("z" * 100 + "\n")
with open("out/3_wide.out", "w") as f:
    seqs = lnds_all("a" * 100)
    for seq in seqs:
        f.write(seq + "\n")
    f.write("\n")
    seqs = lnds_all("z" * 100)
    for seq in seqs:
        f.write(seq + "\n")
    f.write("\n")

# 4_random
with open("in/4_random.txt", "w") as f:
    f.write("5\n")
    random_cases = []
    for _ in range(5):
        length = random.randint(50, 100)
        s = "".join(random.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(length))
        f.write(s + "\n")
        random_cases.append(s)
with open("out/4_random.out", "w") as f:
    for ts in random_cases:
        seqs = lnds_all(ts)
        for seq in seqs:
            f.write(seq + "\n")
        f.write("\n")

# 5_io - maximum output (lots of short strings with many LNDS)
with open("in/5_io.txt", "w") as f:
    f.write("5\n")
    io_cases = []
    # Strings designed to produce many LNDS
    io_cases.append("ab" * 50)
    io_cases.append("mn" * 50)
    io_cases.append("op" * 50)
    io_cases.append("cd" * 50)
    io_cases.append("xy" * 50)
    for ts in io_cases:
        f.write(ts + "\n")
with open("out/5_io.out", "w") as f:
    for ts in io_cases:
        seqs = lnds_all(ts)
        for seq in seqs:
            f.write(seq + "\n")
        f.write("\n")

print("Generated all test cases")