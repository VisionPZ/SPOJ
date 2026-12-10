import os, random

DIGITS = "0123456789ABCDEF"

def digit_value(ch):
    if '0' <= ch <= '9':
        return ord(ch) - 48
    return ord(ch) - 65 + 10

def to_decimal(s, base):
    val = 0
    for ch in s:
        val = val * base + digit_value(ch)
    return val

def from_decimal(val, base):
    if val == 0:
        return "0"
    result = ""
    while val > 0:
        result = DIGITS[val % base] + result
        val //= base
    return result

def oracle(number_str, from_base, to_base):
    from_base = int(from_base)
    to_base = int(to_base)
    int_val = to_decimal(number_str, from_base)
    converted = from_decimal(int_val, to_base)
    if len(converted) > 7:
        return "  ERROR"
    return converted.rjust(7)

def write(name, cases):
    lines = [" ".join(c) for c in cases]
    with open(f"in/{name}.txt", "w") as f:
        f.write("\n".join(lines) + "\n")
    expected = [oracle(*c) for c in cases]
    with open(f"out/{name}.out", "w") as f:
        f.write("\n".join(expected) + "\n")

assert oracle("1111000", "2", "10") == "    120"
assert oracle("1111000", "2", "16") == "     78"
assert oracle("2102101", "3", "10") == "   1765"
assert oracle("2102101", "3", "15") == "    7CA"
assert oracle("12312", "4", "2") == "  ERROR"
assert oracle("1A", "15", "2") == "  11001"
assert oracle("1234567", "10", "16") == " 12D687"
assert oracle("ABCD", "16", "15") == "   D071"
assert oracle("0", "10", "2") == "      0"
assert oracle("F", "16", "10") == "     15"
assert oracle("7FFFFFFF", "16", "2") == "  ERROR"

os.makedirs("in", exist_ok=True)
os.makedirs("out", exist_ok=True)

rng = random.Random(20261201)

write("1_sample", [
    ("1111000", "2", "10"),
    ("1111000", "2", "16"),
    ("2102101", "3", "10"),
    ("2102101", "3", "15"),
    ("12312", "4", "2"),
    ("1A", "15", "2"),
    ("1234567", "10", "16"),
    ("ABCD", "16", "15"),
])

write("2_edges", [
    ("0", "2", "2"),
    ("0", "10", "16"),
    ("0", "16", "2"),
    ("0", "2", "16"),
    ("1", "2", "2"),
    ("1", "10", "16"),
    ("F", "16", "10"),
    ("F", "16", "2"),
    ("F", "16", "16"),
    ("FFFFFF", "16", "10"),
    ("FFFFFF", "16", "2"),
    ("7777777", "8", "16"),
    ("1111111", "2", "16"),
])

write("3_wide", [
    ("7FFFFFFF", "16", "10"),
    ("7777777", "8", "10"),
    ("7777777", "8", "2"),
    ("1111111", "2", "16"),
    ("0", "2", "2"),
    ("F", "16", "2"),
    ("1", "2", "10"),
    ("10", "10", "16"),
    ("100", "10", "8"),
    ("1000", "10", "2"),
    ("10000", "10", "3"),
    ("100000", "10", "4"),
    ("1000000", "10", "5"),
    ("10000000", "10", "2"),
    ("7FFFFFFF", "16", "2"),
])

write("4_random", [])

for _ in range(100):
    from_base = rng.randint(2, 16)
    to_base = rng.randint(2, 16)
    digit_count = rng.randint(1, 6)
    num = ""
    for _ in range(digit_count):
        num = num + DIGITS[rng.randint(0, from_base - 1)]
    if num[0] == "0":
        num = DIGITS[rng.randint(1, from_base - 1)] + num[1:]
    write("4_random", [(num, str(from_base), str(to_base))])

write("5_io", [])

io_base_from = 10
io_base_to = 2
for val in range(0, 1000):
    write("5_io", [(str(val), str(io_base_from), str(io_base_to))])

print("generated")