# MSUBSTR - Mirror Strings !!! (SPOJ)

<https://www.spoj.com/problems/MSUBSTR/>

## Problem

A mirror string is the reverse of a string. For each test string, find the length of the longest substring that equals its own mirror (a palindrome) and how many substrings achieve that length.

| item | bound |
|---|---|
| cases t | up to 200 |
| string length l | 1 to 3000 |
| alphabet | lowercase a-z |
| time limit | 1 s |

Sample:

```
3
lalit
abedcdetr
abcde
```

Output:

```
3 1
5 1
1 5
```

## Idea

Every palindrome is centred either on a character (odd length) or between two characters (even length). Manacher's algorithm computes, for every centre, the largest radius that is still a palindrome, in linear time, by reusing the radius of the mirrored centre inside the current rightmost palindrome.

For each centre the maximal radius gives one palindrome per length up to the maximum, so a centre contributes a longest substring exactly when its maximal length equals the global maximum. The answer is the maximum length and the number of centres attaining it.

## Why It Works

1. A substring is its own mirror exactly when it reads the same forwards and backwards, i.e. it is a palindrome.
2. Palindromes are nested around a centre, so a centre whose radius reaches `r` contains exactly one palindrome of every length up to `2r-1` (odd) or `2r` (even).
3. If a centre could reach beyond the global maximum, the global maximum would be larger; hence centers counted with equality are exactly the occurrences of the longest palindrome.
4. Odd centres only produce odd lengths and even centres only even lengths, so no palindrome is counted twice.
5. Manacher's reuse of the mirrored radius never skips an expansion: each successful comparison extends the right boundary, so the total work is linear.

| term | meaning |
|---|---|
| `oddRadius[i]` | radius of the longest odd palindrome centred at i |
| `evenRadius[i]` | radius of the longest even palindrome centred between i-1 and i |
| `bestLength` | longest palindromic substring length |
| `bestCount` | number of substrings with that length |

## Code

```cpp
      int radius = index > right ? 1
                                 : std::min(oddRadius[left + right - index],
                                            right - index + 1);
```

```cpp
      if (2 * oddRadius[index] - 1 == bestLength) bestCount++;
      if (2 * evenRadius[index] == bestLength) bestCount++;
```

## Complexity

| phase | time | space |
|---|---|---|
| one string | O(l) | O(l) |
| all t strings | O(sum l) | O(max l) |

| measure | Big O |
|---|---|
| time | linear in the input |
| space | linear in the longest string |
