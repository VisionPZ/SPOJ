# LASTDIG2 - The Last Digit (SPOJ)

<https://www.spoj.com/problems/LASTDIG2/>

## Problem

For each pair (a, b) print the last digit of a^b, where a can have up to 1000
digits and b goes up to 922*10^15. The source limit is 700 bytes.

| item | bound |
|---|---|
| test cases t | up to 30 |
| digits of a | 1 to 1000 |
| b | 0 to 922*10^15 |

Sample:

```
3
3 10
6 2
150 53
```

Output:

```
9
6
0
```

## Idea

Only the last digit of a matters, so read a as a string and keep its final
character. Powers of any digit repeat with a period dividing 4, so reduce b
modulo 4 (mapping 0 to 4 when b > 0) and multiply that many times.

## Why It Works

1. (a mod 10) determines a^b mod 10, and a's last character is a mod 10.
2. For every digit d, d^(k+4) == d^k (mod 10), because the cycle of d modulo 10
   divides 4; so only b mod 4 matters.
3. When b mod 4 == 0 and b > 0 the effective exponent is 4, and d^4 is the last
   element of the cycle.
4. b == 0 always gives 1, even for a == 0, which the `b && !e` guard preserves.

| term | meaning |
|---|---|
| `d` | last digit of a |
| `e` | effective exponent, in 1..4, or 0 for b == 0 |

## Code

```cpp
int d=a[0]-'0';for(int i=1;a[i];i++)d=a[i]-'0';
```

```cpp
int e=(int)(b%4);if(b&&!e)e=4;int r=1;while(e--)r=r*d%10;
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(digits of a + 4) | O(digits of a) |
| all cases | O(total digits + 4t) | O(1000) |

| measure | Big O |
|---|---|
| time | linear in the input |
| space | O(1000) characters |
