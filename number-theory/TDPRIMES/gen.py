import math, os

LIMIT = 100_000_000
half = LIMIT // 2
sieve = bytearray([1]) * half
sieve[0] = 0
for i in range(1, math.isqrt(LIMIT) // 2 + 1):
    if sieve[i]:
        p = 2 * i + 1
        start = (p * p) // 2
        sieve[start::p] = bytearray(len(sieve[start::p]))

primes = [2] + [2 * i + 1 for i in range(1, half) if sieve[i]]
assert len(primes) == 5761455
sampled = primes[0::100]
assert sampled[0] == 2
assert sampled[1] == 547
assert sampled[2] == 1229
assert sampled[-1] == 99998953

os.makedirs("in", exist_ok=True)
os.makedirs("out", exist_ok=True)

with open("in/1_sample.txt", "w") as f:
    f.write("")
with open("out/1_sample.out", "w") as f:
    f.write("".join(f"{p}\n" for p in sampled))

with open("in/2_empty_whitespace.txt", "w") as f:
    f.write("\n")
with open("out/2_empty_whitespace.out", "w") as f:
    f.write("".join(f"{p}\n" for p in sampled))

print("generated", len(sampled), "sampled primes")
