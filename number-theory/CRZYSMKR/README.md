# CRZYSMKR - Crazy Smoker (SPOJ)

<https://www.spoj.com/problems/CRZYSMKR/>

## Problem

For each test case with an integer N, print the minimum M such that
F(N) = 34^N + 30N + 32 + M is divisible by 11.

| item | bound |
|---|---|
| cases T | up to 10^6 |
| N | 1 to 10^18 |

Sample input:

```
2
1
2
```

Sample output:

```
3
6
```

## Idea

Reduce everything modulo 11: 34 ≡ 1, 30 ≡ 8 and 32 ≡ 10. The base value is
34^N + 30N + 32 ≡ 1 + 8N + 10 = 8N + 11 ≡ 8N (mod 11), so the needed
modification is M ≡ -8N ≡ 3N (mod 11), and the minimum non-negative M is
`(3N) mod 11`.

## Why It Works

1. 34 = 3·11 + 1, hence 34^N ≡ 1 (mod 11) for every N ≥ 1.
2. F(N) ≡ 1 + 8N + 10 + M = 8N + 11 + M ≡ 8N + M (mod 11).
3. C(N) = 0 needs M ≡ -8N (mod 11), and -8 ≡ 3, so M ≡ 3N (mod 11).
4. The least non-negative residue `(3N) mod 11` is the minimum M, and it is 0 exactly when N is a multiple of 11.

| term | meaning |
|---|---|
| `34^N mod 11` | always 1 |
| `M` | smallest non-negative residue making F(N) ≡ 0 |

## Code

```cpp
        const unsigned long long remainder = (n % 11) * 3 % 11;
```

```cpp
        while (position < length && input[position] >= '0' && input[position] <= '9') {
            value = value * 10 + static_cast<unsigned long long>(input[position] - '0');
            ++position;
        }
```

```cpp
        if (remainder >= 10) {
            output[written++] = '1';
            output[written++] = '0';
        } else {
            output[written++] = static_cast<char>('0' + remainder);
        }
```

## Complexity

| measure | Big O |
|---|---|
| time | O(T), one modular reduction per case |
| space | O(1), fixed read and write buffers |
