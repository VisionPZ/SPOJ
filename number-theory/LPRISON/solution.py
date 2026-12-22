import sys

SCALE = 10 ** 500


def integer_root(value):
    root = 1 << ((value.bit_length() + 1) // 2)
    while True:
        guess = (root + value // root) // 2
        if guess >= root:
            return root
        root = guess


data = sys.stdin.buffer.read().split()
case_count = int(data[0])
lines = []
for token in data[1:1 + case_count]:
    prisoners = int(token)
    root = integer_root(prisoners)
    scaled, remainder = divmod(root * SCALE, prisoners)
    if 2 * remainder >= prisoners:
        scaled += 1
    text = str(scaled).rjust(501, "0")
    lines.append(text[:-500] + "." + text[-500:])
sys.stdout.write("\n".join(lines) + "\n")
