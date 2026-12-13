# ADATEAMS - Ada and Teams (SPOJ)

<https://www.spoj.com/problems/ADATEAMS/>

## Problem

N schools exist and exactly A of them participate. Each school has B students and exactly D of them participate. Count the combinations of students.

| item | bound |
|---|---|
| lines | up to 10^4 |
| N, B | up to 10^6 |
| A | 1 to N |
| D | 1 to B |
| answer | modulo 10^9+7 |

Sample input:

```
2 1 2 2
2 2 2 1
2 1 2 1
4 3 3 2
4 2 1 1
10 4 12 7
50 30 44 20
```

Sample output:

```
2
4
4
108
6
625817778
154746653
```

## Idea

The answer per line is `C(N, A) * C(B, D)^A mod 10^9+7`. Precompute factorials and inverse factorials up to the largest N or B in the input once, then each line costs two binomial lookups and one modular exponentiation.

## Why It Works

1. Choosing the participating schools: `C(N, A)`.
2. Each participating school independently chooses D of its B students: `C(B, D)`, raised to the A chosen schools.
3. `C(n, k) = n! / (k! (n-k)!)`, and the inverse factorial comes from Fermat: `inv(x) = x^(p-2) mod p` for the prime p = 10^9+7.
4. Every n is at most 10^6 < p, so no factorial is divisible by p and every inverse exists.

| term | meaning |
|---|---|
| `choose(n, k)` | binomial coefficient modulo 10^9+7 |
| `power(base, exponent)` | modular exponentiation |

## Code

```cpp
  inverseFactorial[limit] = power(factorial[limit], kMod - 2);
  for (int value = limit; value > 0; value--) {
    inverseFactorial[value - 1] = inverseFactorial[value] * value % kMod;
  }
```

```cpp
    long long perSchool = choose(item.students, item.chosenStudents);
    long long answer = choose(item.schools, item.chosenSchools) *
                       power(perSchool, item.chosenSchools) % kMod;
```

## Complexity

| phase | time | space |
|---|---|---|
| preprocessing | O(M) | O(M) |
| each line | O(log A) | O(1) |

M is the largest N or B in the input, at most 10^6.

| measure | Big O |
|---|---|
| time | O(M + L log A) |
| space | O(M) |
