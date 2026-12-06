# FACTMODP — Factorial Modulo Prime (SPOJ)

<https://www.spoj.com/problems/FACTMODP/>

## Problem

For each pair (N, P) in the input, output the remainder of N! divided by P, where P is prime.

The first line holds the number of queries T. Each of the next T lines holds N and P. Output one answer per line.

| item | bound |
|---|---|
| queries | 1 to 100000 |
| N | 0 to 10¹¹ |
| P | prime, 2 to 10¹¹ |
| total √P | at most 320000 per input file |
| judge time | 10 s (the page lists a 10 s to 15 s range) |
| memory | 1536 MB |

Sample input:

```
3
1000 9907
1000000 9999907
10000000000 99999999907
```

Sample output:

```
4494
3354924
40583077821
```

## Idea

Build the factorial by doubling a list of block products, like folding a strip of paper so two offset rows meet.

Pick a block size v, a power of two at least √N, and write g(x) = (x+1)(x+2)···(x+v). Then N! is the product of g(0), g(v), g(2v), … over the full blocks, times the few leftover numbers. The program never forms g as a coefficient list. It keeps the values of g_d(x) = (x+1)···(x+d) at the points 0, v, 2v, …, dv, and doubles d until d = v. The identity g_{2d}(x) = g_d(x)·g_d(x+d) turns one doubling into three shifted copies of the current sample list.

Each shift is one polynomial multiplication, because Lagrange interpolation writes the new values as a convolution of two short sequences. A number-theoretic transform performs that product, and three friendly primes rebuild each coefficient exactly modulo P. The cost per query is O(√N log N) field operations, while multiplying 1, 2, …, N one by one costs O(N), which reaches 10¹¹ steps.

When N is close to P, the program computes the shorter complement instead. Wilson's theorem gives N! = (−1)^{k+1} / k! with k = P−1−N, so the work follows the smaller side.

## Why It Works

1. If N ≥ P, the product 1·2···N contains P as a factor, so the remainder is zero.
2. With v a power of two at least √N, the numbers 1 through q·v split into q blocks of v, and block k equals g(k·v).
3. The identity g_{2d}(x) = g_d(x)·g_d(x+d) holds for every x, so block values for 2d come from values for d.
4. A degree-d polynomial is fixed by d+1 samples, so the list at 0, v, …, dv determines g_d everywhere.
5. Lagrange interpolation evaluates that polynomial at m, m+1, …, m+d with one convolution, which is the shift step.
6. Three transform primes recover every convolution coefficient exactly, because their product exceeds the largest possible coefficient.
7. The leftover tail has fewer than v factors, and Wilson's theorem handles the case where P−1−N is smaller than N.

| term | meaning |
|---|---|
| `v` | block size, a power of two at least √N |
| `g_d` | polynomial (x+1)(x+2)···(x+d) |
| `samples` | values of g_d at 0, v, 2v, …, dv |
| `shift` | new values of g_d at one offset of the same grid |
| `δ(i)` | ∏(i−j) over j ≠ i, equal to (−1)^{d−i} i! (d−i)! |
| `Δ(m,k)` | ∏(m+k−j) over j = 0…d, the interpolation scaling |

The shift formula for h(x) = g_d(v·x), where h is known at 0, 1, …, d:

h(m+k) = Δ(m,k) · Σ h(i) / (δ(i)·(m+k−i))

The sum is a convolution of h(i)/δ(i) with 1/(m+k−i), so one transform pair evaluates all d+1 new points.

Worked trace with N = 10, P = 11, v = 4, q = 2 and remainder 2:

| step | d | values at 0, 4, 8, 12, 16 |
|---|---|---|
| start | 1 | 1, 5 |
| double | 2 | 2, 8, 2 |
| double | 4 | 2, 8, 0, 10, 10 |

The first doubling checks the identity: g_2(0) = 1·2 = 2, g_2(4) = 5·6 ≡ 8, g_2(8) = 9·10 ≡ 2. The block product is g_4(0)·g_4(4) = 2·8 ≡ 5, the tail is 9·10 ≡ 2, and 5·2 ≡ 10, which is 10! modulo 11.

## Code

**Bulk input and unsigned scanner.** All input is read once and parsed by index.

```cpp
static u64 nextUnsigned() {
    while (scanPos < inputData.size() && (inputData[scanPos] < '0' || inputData[scanPos] > '9')) scanPos += 1;
    u64 value = 0;
    while (scanPos < inputData.size() && inputData[scanPos] >= '0' && inputData[scanPos] <= '9') {
        value = value * 10 + (inputData[scanPos] - '0');
        scanPos += 1;
    }
    return value;
}
```

The scan skips every non-digit, so spaces, newlines and carriage returns all work.
Each input value is non-negative, so no sign branch is needed.
The scanner allocates nothing.

**Transform stage.** One butterfly with a precomputed twiddle factor.

```cpp
    const vector<u64>& roots = stageRoots<modulus, root>();
    for (int length = 2; length <= size; length <<= 1) {
        int half = length >> 1;
        const u64* stage = roots.data() + half;
        for (int start = 0; start < size; start += length) {
            for (int offset = 0; offset < half; offset += 1) {
                u64 left = values[start + offset];
                u64 right = values[start + offset + half] * stage[offset] % modulus;
                u64 sum = left + right;
                if (sum >= modulus) sum -= modulus;
                u64 difference = left + modulus - right;
                if (difference >= modulus) difference -= modulus;
                values[start + offset] = sum;
                values[start + offset + half] = difference;
            }
        }
    }
```

The twiddle table removes one multiplication per butterfly.
The two branches keep each value below the modulus without division.
The inverse transform reverses the array and reuses the same loop.

**Shift of the sample list.** One convolution per new offset.

```cpp
    vector<u64> denominators(span);
    u64 current = (shift + prime - degree) % prime;
    for (int j = 0; j < span; j += 1) {
        denominators[j] = current;
        current += 1;
        if (current == prime) current = 0;
    }
    vector<u64> inverses;
    invertAll(denominators, inverses, prime);
    vector<vector<u64>> products(3);
    for (int which = 0; which < 3; which += 1) {
        vector<u64> work(plan.transformSize, 0);
        for (int j = 0; j < span; j += 1) work[j] = inverses[j] % transformMod[which];
        transformForward(which, work);
        for (int i = 0; i < plan.transformSize; i += 1) work[i] = work[i] * plan.spectra[which][i] % transformMod[which];
        transformInverse(which, work);
        products[which].swap(work);
    }
```

The denominator window spans 2d+1 consecutive values around the shift.
One batch inversion makes all of them invertible in linear time.
If a target point equals an old sample, the code returns that sample and skips the formula.

**Doubling step.** Three shifts build the next sample list.

```cpp
static vector<u64> growSamples(const vector<u64>& samples, int degree, u64 blockSize, u64 prime) {
    u64 inverseBlock = powerMod(blockSize % prime, prime - 2, prime);
    u64 shiftFirst = (u64)((u128)degree * inverseBlock % prime);
    u64 shiftSecond = degree % prime;
    u64 shiftThird = (shiftFirst + shiftSecond) % prime;
    ShiftPlan plan = preparePlan(samples, degree, prime);
    vector<u64> first = shiftSamples(samples, plan, degree, shiftFirst, prime);
    vector<u64> second = shiftSamples(samples, plan, degree, shiftSecond, prime);
    vector<u64> third = shiftSamples(samples, plan, degree, shiftThird, prime);
    vector<u64> grown(2 * degree + 1);
    for (int k = 0; k <= degree; k += 1) grown[k] = (u64)((u128)samples[k] * first[k] % prime);
    for (int k = 1; k <= degree; k += 1) grown[degree + k] = (u64)((u128)second[k] * third[k] % prime);
    return grown;
}
```

The three offsets are d, d·v and d·v+d in the original coordinates.
The first loop covers the even half of the new list and the second loop the odd half.
One plan holds the transformed coefficients, so the three shifts share it.

**Driver.** Block product plus tail, with the Wilson shortcut.

```cpp
static u64 factorialModulo(u64 number, u64 prime) {
    if (number >= prime) return 0;
    if (number <= directLimit) return directProduct(number, prime);
    u64 reduced = min(number, prime - 1 - number);
    u64 value;
    if (reduced <= directLimit) {
        value = directProduct(reduced, prime);
    } else {
        u64 blockSize = 1;
        while (blockSize * blockSize < reduced) blockSize <<= 1;
        vector<u64> samples(2);
        samples[0] = 1;
        samples[1] = (blockSize + 1) % prime;
        for (u64 degree = 1; degree < blockSize; degree <<= 1)
            samples = growSamples(samples, (int)degree, blockSize, prime);
        u64 blocks = reduced / blockSize;
        u64 remainder = reduced % blockSize;
        value = 1;
        for (u64 j = 0; j < blocks; j += 1) value = (u64)((u128)value * samples[j] % prime);
        for (u64 i = 1; i <= remainder; i += 1) value = (u64)((u128)value * ((blocks * blockSize + i) % prime) % prime);
    }
    if (number == reduced) return value;
    u64 inverse = powerMod(value, prime - 2, prime);
    if ((reduced & 1) == 0) return (prime - inverse) % prime;
    return inverse;
}
```

Small inputs take the direct product and skip every tree.
The doubling loop raises the block size to the first power of two at least √N.
The final two loops multiply the full blocks and the short tail.
The Wilson branch inverts the complement and applies the sign.

## Complexity

With v the first power of two at least √N, each doubling level costs O(d log d), and the levels sum to O(v log v).

| phase | time | space |
|---|---|---|
| prepare and transform one shift | O(d log d) | O(d) |
| all doubling levels | O(v log v) | O(v) |
| multiply blocks and tail | O(v) | O(1) |
| one query | O(√N log N) | O(√N) |

Total time over an input file is O(Σ√P·log P), bounded by the stated sum of √P. Space is O(√P) per query. Multiplying every factor one by one would cost O(N), which is far larger when N approaches 10¹¹.
