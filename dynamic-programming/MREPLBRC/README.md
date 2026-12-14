# MREPLBRC - Bracket sequence (SPOJ)

<https://www.spoj.com/problems/MREPLBRC/>

## Problem

A string over `()[]{}` has some characters replaced by `?`. Count the ways to fill every `?` with a bracket so the result is a regular bracket sequence, and print the last five decimal digits of that count.

| item | bound |
|---|---|
| N | 2 to 200, even |
| characters | `()[]{}?` |
| judge limit | 1 s, 1536 MB |
| source limit | 50000 B |

Sample:

```
16
???[???????]????
```

Output:

```
92202
```

Padding rule: a count of 12300050 prints `00050`, while a count of 123 prints `123`. The five-digit padding applies only when the exact count has more than five digits.

## Idea

Every non-empty regular sequence has a unique outer pair: the first character matches some later position `k`, the inside `[1, k-1]` is regular, and the remainder `[k+1, end]` is regular. Summing over all possible partners gives an interval DP.

`waysMod[i][j]` is the count modulo 100000. `waysCap[i][j]` is the same count saturated at 100000, which remembers whether the exact count already reached five digits. Both are filled for every interval.

## Why It Works

1. The first character of a regular sequence is an opening bracket, and the closing bracket that matches it splits the string into two independent regular parts.
2. A pair contributes 1 way when the two characters are a fixed matching pair, 3 ways when both are `?` (one per bracket type), and 0 otherwise.
3. The inside and the remainder are independent, so their counts multiply; the sum over all partners counts every regular sequence exactly once.
4. Saturation is exact: `min(100000, a + b)` and `min(100000, c * a * b)` equal the true value capped at 100000 whenever the inputs are capped, so `waysCap[0][n-1] == 100000` exactly when the true count has more than five digits.
5. Modulo arithmetic is safe because only addition and multiplication are used.

## Code

Pair contribution:

```cpp
int pairWays(char left, char right) {
  if (left == '?' && right == '?') return 3;
  if (left == '?') {
    if (right == ')' || right == ']' || right == '}') return 1;
    return 0;
  }
```

Interval transition:

```cpp
        for (int match = start + 1; match <= end; match += 2) {
          int ways = pairWays(text[start], text[match]);
          if (ways == 0) continue;
          long long leftMod = start + 1 <= match - 1 ? waysMod[start + 1][match - 1] : 1;
          long long rightMod = match + 1 <= end ? waysMod[match + 1][end] : 1;
          totalMod = (totalMod + ways * leftMod % kMod * rightMod) % kMod;
          long long leftCap = start + 1 <= match - 1 ? waysCap[start + 1][match - 1] : 1;
          long long rightCap = match + 1 <= end ? waysCap[match + 1][end] : 1;
          long long termCap = ways * leftCap * rightCap;
          if (termCap > kCap) termCap = kCap;
          totalCap += termCap;
          if (totalCap > kCap) totalCap = kCap;
        }
```

Output:

```cpp
    long long answer = waysMod[0][length - 1];
    if (waysCap[0][length - 1] >= kCap) {
      std::printf("%05lld\n", answer);
    } else {
      std::printf("%lld\n", answer);
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one string | O(N^3) | O(N^2) |
| maximum N = 200 | about 1.3 million transitions | two 205 x 205 tables |

| measure | Big O |
|---|---|
| time | O(N^3) |
| space | O(N^2) |
