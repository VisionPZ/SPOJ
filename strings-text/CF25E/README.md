# CF25E - Test (SPOJ)

<https://www.spoj.com/problems/CF25E/>

## Problem

Each test case gives three non-empty lowercase strings s1, s2, s3, each at most 100000 characters, and cases repeat until EOF. For every case, output the length of the shortest string that contains all three as substrings.

| item | bound |
|---|---|
| length of each si | 1 to 100000 |
| test cases | until EOF |

Sample:

```
ab
bc
cd
abacaba
abaaba
x
```

Output:

```
4
11
```

## Idea

Drop any string that is a substring of another one. For the remaining strings no string contains another, so a shortest common superstring merges them in some order, and the length of an order is the sum of the lengths minus the suffix-prefix overlaps of consecutive strings. Each overlap is the largest border between the suffix of one string and the prefix of the next, found with a KMP prefix function, and all orders (at most six) are tried.

## Why It Works

1. If si occurs inside sj, every superstring of sj already contains si, so si adds no constraint.
2. In a shortest superstring, order the remaining strings by the start of one occurrence. The distance between consecutive starts is at least |a| minus the longest suffix-prefix overlap of a and b, so the length is at least sum of lengths minus the consecutive overlaps.
3. Merging consecutive strings at their maximum overlap realizes exactly that bound, so the best order gives the true optimum.
4. The overlap of a and b is the last prefix-function value of `b + '#' + a`: `#` never matches, so no border crosses the separator and the value is at most |b|.

## Code

```cpp
int overlap(const std::string &left, const std::string &right) {
  std::string joined = right;
  joined.push_back('#');
  joined += left;
  std::vector<int> pi = prefixFunction(joined);
  return pi.back();
}
```

```cpp
    do {
      int length = static_cast<int>(kept[order[0]].size());
      for (int position = 1; position < static_cast<int>(order.size()); position++) {
        length += static_cast<int>(kept[order[position]].size()) -
                  overlap(kept[order[position - 1]], kept[order[position]]);
      }
      if (best < 0 || length < best) {
        best = length;
      }
    } while (std::next_permutation(order.begin(), order.end()));
```

## Complexity

| phase | time | space |
|---|---|---|
| prefix function of one string | O(n) | O(n) |
| one test case | O(n1 + n2 + n3) | O(n1 + n2 + n3) |
| all test cases | O(total input) | O(longest string) |

| measure | Big O |
|---|---|
| time | linear in the input size |
| space | linear in the longest string |
