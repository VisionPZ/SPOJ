# NGM2 - A Game with Numbers (SPOJ)

<https://www.spoj.com/problems/NGM2/>

## Problem

Numbers from 1 to N are written down. For each of K given values, every multiple of it (including itself) is cancelled. Count the numbers that survive.

| item | bound |
|---|---|
| N | up to 10^9 |
| K | up to 15 |
| each value | at most 100 |

Sample:

```
10 3
2 4 5
```

Output:

```
4
```

The survivors are 1, 3, 7 and 9.

## Idea

A number survives when no given value divides it, so the cancelled set is the union of K multiple sets. Its size follows from inclusion-exclusion: for every nonempty subset, add `floor(N / lcm)` for odd sizes and subtract it for even sizes. A subset whose LCM exceeds N contributes zero, so the LCM is accumulated with a cap and abandoned as soon as it passes N.

## Why It Works

1. A number is cancelled exactly when it is divisible by at least one value, i.e. when it lies in the union of the K multiple sets.
2. Inclusion-exclusion expresses the size of a union as the alternating sum over nonempty subsets of the intersection sizes, and the intersection of the multiple sets of a subset is the multiple set of their LCM: `floor(N / lcm)`.
3. When the LCM exceeds N that term is zero, so dropping the subset changes nothing; `lcm > limit / factor` is exactly `lcm * factor > limit` in integer arithmetic, so the test never overflows.
4. The answer is N minus the union size.
5. A value that is a multiple of another value has a multiple set contained in the other's, so discarding it leaves the union unchanged; the same filter removes duplicates.

| term | meaning |
|---|---|
| `limit` | N, the largest written number |
| `lcm` | least common multiple of a chosen subset |
| `cancelled` | union size accumulated so far |

## Code

```cpp
            long long factor = values[index] / std::gcd(lcm, values[index]);
            if (lcm > limit / factor) {
                fits = false;
                break;
            }
            lcm *= factor;
```

```cpp
        long long multiples = limit / lcm;
        if ((bits & 1) != 0) {
            cancelled += multiples;
        } else {
            cancelled -= multiples;
        }
```

Finally the surviving count is printed:

```cpp
    std::printf("%lld\n", limit - cancelled);
```

## Complexity

| phase | time | space |
|---|---|---|
| one test file | O(2^K * K) | O(K) |

| measure | Big O |
|---|---|
| time | at most 32768 subsets times 15 values |
| space | two arrays of 15 values |
