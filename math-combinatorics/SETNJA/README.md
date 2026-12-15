# SETNJA - Setnja (SPOJ)

<https://www.spoj.com/problems/SETNJA/>

## Problem

A walk on an infinite binary tree starts at the root labeled 1. `L` jumps to the left child `2*X`, `R` to the right child `2*X+1`, `P` pauses. A pattern of `L`, `R`, `P` and `*` describes a set of walks, where `*` is any of the three moves, and the value of the set is the sum of the labels of all its walks. Given a pattern of at most 10000 characters, print that value.

| item | bound |
|---|---|
| pattern length | up to 10000 |
| alphabet | `L`, `R`, `P`, `*` |
| answer | up to about 7000 decimal digits |

Sample:

```
L*R
```

Output:

```
25
```

## Idea

Scan the pattern left to right while keeping two big integers for the prefix: `count`, the number of walks, and `total`, the sum of their end labels. A fixed move transforms every walk the same way, and `*` applies the three moves at once:

| char | count | total |
|---|---|---|
| `L` | unchanged | `2*total` |
| `R` | unchanged | `2*total + count` |
| `P` | unchanged | `total` |
| `*` | `3*count` | `5*total + count` |

The answer is `total` after the last character. Both values grow beyond 64 bits (up to `3^10000` and roughly `5^10000`), so they are held in a base-`10^9` big integer and printed in full.

## Why It Works

1. A walk ending at node `X` that takes `L` ends at `2X`, so the summed labels double: `sum 2X = 2*total`.
2. A walk that takes `R` ends at `2X+1`, so the sum becomes `2*total + count`, one extra per walk.
3. A pause leaves every end node unchanged, so both values stay.
4. `*` is the union of the three moves, giving `total + 2*total + (2*total + count) = 5*total + count`, and each walk splits into three, giving `3*count`.
5. By induction these two values are exactly the count and label sum of all walks matching the prefix, so the final `total` is the value of the set.

| term | meaning |
|---|---|
| `count` | number of walks matching the prefix |
| `total` | sum of the end labels of those walks |

## Code

```cpp
    switch (pattern[index]) {
      case 'L':
        total.multiply(2);
        break;
      case 'R':
        total.multiply(2);
        total.add(count);
        break;
      case 'P':
        break;
      default:
        total.multiply(5);
        total.add(count);
        count.multiply(3);
        break;
    }
```

```cpp
  void multiply(std::uint32_t factor) {
    std::uint64_t carry = 0;
    for (std::uint32_t &limb : limbs) {
      std::uint64_t value = static_cast<std::uint64_t>(limb) * factor + carry;
      limb = static_cast<std::uint32_t>(value % kBase);
      carry = value / kBase;
    }
    while (carry != 0) {
      limbs.push_back(static_cast<std::uint32_t>(carry % kBase));
      carry /= kBase;
    }
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| one pattern character | O(D) | O(D) |
| whole pattern | O(N*D) | O(D) |

| measure | Big O |
|---|---|
| time | O(N*D), D = number of base-`10^9` limbs (at most ~7000 digits) |
| space | O(D) |
