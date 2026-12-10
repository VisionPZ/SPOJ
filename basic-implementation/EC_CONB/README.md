# EC_CONB — Even Numbers (SPOJ)

<https://www.spoj.com/problems/EC_CONB/>

## Problem

Read N positive integers. Odd numbers stay as they are; even numbers are replaced by their binary representation reversed left to right. Print the resulting N lines.

| item | bound |
|---|---|
| N | up to large counts |
| a_i | 1 to 10^7 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
5
10
8
3
5
2
```

Output:

```
5
1
3
5
1
```

## Idea

For an even number, peel bits from the low end and push them onto the result: `result = (result << 1) | (value & 1)`. Odd numbers are printed unchanged. Dropping trailing zero bits is automatic because the loop stops at the last one bit.

## Why It Works

1. Each step moves the lowest remaining bit to the end of the result, so after all bits the order is reversed.
2. An even number has at least one trailing zero, which becomes a leading zero and disappears.
3. Odd numbers are unchanged by definition of the task.

| term | meaning |
|---|---|
| `value` | remaining bits to move |
| `result` | reversed bits so far |

## Code

```cpp
static int reverseBits(int value) {
  int result = 0;
  while (value) {
    result = (result << 1) | (value & 1);
    value >>= 1;
  }
  return result;
}
```

## Complexity

| phase | time | space |
|---|---|---|
| one number | O(bits) | O(1) |

| measure | Big O |
|---|---|
| time | O(N log a) |
| space | O(1) |
