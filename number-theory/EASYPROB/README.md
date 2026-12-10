# EASYPROB (SPOJ)

<https://www.spoj.com/problems/EASYPROB/>

## Problem

There is no input. Print the numbers 137, 1315, 73, 136, 255, 1384 and 16385, one per line in that order, each as `n=` followed by its representation as a sum of powers of two where every exponent is itself written in the same notation: `2` for 2^1, `2(0)` for 2^0, and `2(...)` for higher exponents.

Example of the required form:

```
137=2(2(2)+2+2(0))+2(2+2(0))+2(0)
1315=2(2(2+2(0))+2)+2(2(2+2(0)))+2(2(2)+2(0))+2+2(0)
```

| item | bound |
|---|---|
| input | none |
| output lines | 7 |
| judge limit | 1 s, 1536 MB, 50000 B source |

## Idea

Write a recursive formatter: for a value, list the set bits from the highest down, and for each bit b emit `2(0)` when b is 0, `2` when b is 1, and `2(` plus the formatted b plus `)` otherwise. Format the number itself the same way.

## Why It Works

1. Every positive integer is a sum of distinct powers of two, so the terms are exactly its set bits.
2. The exponent is written with the same rule, applied recursively until it reaches 0 or 1.
3. The base cases `2(0)` and `2` match the required notation, so the recursion terminates in the required form.

| term | meaning |
|---|---|
| `term(b)` | the text for the power 2^b |
| `exponentForm(v)` | the sum-of-powers text for v |

## Code

```cpp
static std::string term(int exponent) {
  if (exponent == 1) return "2";
  if (exponent == 0) return "2(0)";
  return "2(" + exponentForm(exponent) + ")";
}
```

## Complexity

| phase | time | space |
|---|---|---|
| formatting | O(1), a handful of five-bit values | O(1) |

| measure | Big O |
|---|---|
| time | O(1) |
| space | O(1) |
