# CHEFJUN — Prime Pattern (SPOJ)

<https://www.spoj.com/problems/CHEFJUN/>

## Problem

A robot walks an outward square spiral on an infinite grid and numbers every square it visits, starting with 0 on the origin. Squares whose number is prime are painted black. For a query coordinate, report the Manhattan distance to the nearest black square.

Input starts with the number of queries T, then T lines each holding x and y. Output is one distance per line.

| Item | Bound |
|---|---|
| Queries T | at most 500 |
| Coordinates x, y | between -2000000 and 2000000 |
| Largest square number | about 1.6 * 10^13 |
| Judge limit | 1.159 s, 1536 MB, 50000 B source |

The coordinate bound fixes the largest square number, so every value fits in a signed 64-bit integer.

The sample input:

```
8
0 0
1 0
1 1
0 1
3 3
-3 -3
-1 2
0 -3
```

The sample output:

```
1
1
0
0
1
1
2
2
```

## Idea

Think of the grid as a pond: drop the query square in the middle and inspect each ripple in turn until one carries a black tile. The nearest black square is the first prime-numbered square met while the Manhattan ring grows.

The program uses three pieces. A closed-form index turns any coordinate into its spiral number. A diamond expansion checks every square at distance 0, then 1, then 2, and stops at the first prime. A deterministic Miller-Rabin test decides primality for numbers up to about 1.6 * 10^13.

Each candidate costs one index computation plus one primality test. The search stops after a few rings because primes are dense: roughly one in thirty numbers is prime, and a ring at distance d offers 4d squares.

Simulating the spiral step by step or sieving up to the largest number is hopeless at these coordinates; the ring formula and the local search avoid both. The takeaway: a closed-form position plus a short local search beats any global construction.

## Why It Works

1. The spiral visits rings in order. Ring r = max(|x|, |y|) starts at number (2r-1)^2 and holds 8r squares.
2. Inside one ring each edge is a straight run where the number changes by one per step, so the formula reproduces the walk exactly.
3. Squares at Manhattan distance d number 4d, and expanding d in order visits every square once in increasing distance.
4. The first prime-numbered square found is therefore the nearest black square.
5. Miller-Rabin with witnesses 2, 3, 5, 7, 11, 13 and 17 is exact below 3.4 * 10^14, and the largest square number is about 1.6 * 10^13.

| Term | Meaning |
|---|---|
| `ring` | max(|x|, |y|), the square ring holding the point |
| `(2 * ring - 1) * (2 * ring - 1)` | number at the ring start, one step north of the south-east corner |
| `4 * ring * ring` | number at the north-west corner |
| `sideSquared` | shorthand for 4 * ring * ring |
| `distance` | Manhattan radius currently being checked |

The table names the quantities used by the index formula.

A script trace for (-1,2), whose number is 15:

```
d=0 (-1,2) N=15 prime=False
d=1 (-2,2) N=16 prime=False
d=1 (-1,3) N=34 prime=False
d=1 (-1,1) N=4 prime=False
d=1 (0,2) N=14 prime=False
d=2 (-3,2) N=37 prime=True
```

Every square at distance 1 is composite, and the first square at distance 2 is prime, so the answer is 2. The sample agrees.

## Code

**Index formula.** One ring test per coordinate gives the spiral number.

```cpp
long long squareNumber(long long x, long long y) {
    long long ring = max(llabs(x), llabs(y));
    if (ring == 0) return 0;
    long long sideSquared = 4 * ring * ring;
    if (x == ring && y != -ring) return (2 * ring - 1) * (2 * ring - 1) + (y + ring - 1);
    if (y == ring) return sideSquared - ring - x;
    if (x == -ring) return sideSquared + (ring - y);
    return sideSquared + 3 * ring + x;
}
```

The four branches cover the east, north, west and south edges. The east branch excludes the south-east corner so the south edge owns it. The cost is constant.

**64-bit products.** The modulus stays under 2^44, and a 128-bit product keeps the remainder exact.

```cpp
u64 multiplyMod(u64 left, u64 right, u64 modulus) {
    return (u64)((u128)left * right % modulus);
}
```

**Primality.** Small primes reject most composites before Miller-Rabin runs.

```cpp
bool isPrime(u64 value) {
    if (value < 2) return false;
    static const u64 smallPrimes[] = {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37};
    for (u64 prime : smallPrimes) {
        if (value % prime == 0) return value == prime;
    }
    u64 oddPart = value - 1;
    int powerOfTwo = 0;
    while ((oddPart & 1) == 0) {
        oddPart >>= 1;
        ++powerOfTwo;
    }
    static const u64 witnesses[] = {2, 3, 5, 7, 11, 13, 17};
    for (u64 witness : witnesses) {
        if (witness % value == 0) continue;
        u64 residue = powerMod(witness, oddPart, value);
        if (residue == 1 || residue == value - 1) continue;
        bool composite = true;
        for (int step = 1; step < powerOfTwo; ++step) {
            residue = multiplyMod(residue, residue, value);
            if (residue == value - 1) {
                composite = false;
                break;
            }
        }
        if (composite) return false;
    }
    return true;
}
```

The witness loop squares the residue at most `powerOfTwo` times. A residue that never reaches `value - 1` proves the number composite.

**Diamond search.** Rings grow until a prime shows up.

```cpp
    for (long long distance = 1;; ++distance) {
        for (long long dx = -distance; dx <= distance; ++dx) {
            long long remainder = distance - llabs(dx);
            if (isPrime((u64)squareNumber(x + dx, y + remainder))) return distance;
            if (remainder != 0 && isPrime((u64)squareNumber(x + dx, y - remainder))) return distance;
        }
    }
```

For each `dx` the two squares with |dx| + |dy| = distance are checked. `remainder` is 0 on the top and bottom tips, so the second test is skipped there to avoid a repeat.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Input read | one pass over input bytes | input bytes |
| Per query | O(D^2) candidate squares, each O(log N) primality | constant |
| Output | one buffered write | output bytes |

D is the answer distance and stays small in practice.

| Measure | Big O |
|---|---|
| Time | O(T * D^2 * log N) |
| Space | O(input bytes) |

A sieve over every square number up to 1.6 * 10^13 needs about two terabytes of bits, which is why the local search is the practical choice.
