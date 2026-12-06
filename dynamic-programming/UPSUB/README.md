# UPSUB — Up Subsequence (SPOJ)

<https://www.spoj.com/problems/UPSUB>

## Problem

A string `x` of lowercase letters and an integer `t` (the number of test cases) are given. For each test case, print every longest non-decreasing subsequence (an upsubsequence where `a[j0] ≤ a[j1] ≤ ...`) of the string, in lexicographical order, with a blank line after each case.

| Input | Output | Constraints |
|---|---|---|
| t test cases, each a single line `x` | Sorted list of all max-length upsubsequences + blank line | `|x| ≤ 100`, `t` unbounded, letters `a`-`z` |

| Judge | Limit |
|---|---|
| Time | 2 s |
| Memory | 1536 MB |

### Sample

```
Input:
1
abcbcbcd

Output:
abbbcd
abbccd
abcccd

```

## Idea

Find the longest non-decreasing chains by computing the longest chain each position can start, then walk forward collecting every chain that reaches the maximum length. This is the same problem as printing every longest common subsequence between the string and its sorted version — a classic DP backtracking task where the DP table tracks chain lengths and a DFS enumerates all solutions.

The key trick: compute the length of the longest non-decreasing subsequence (LNDS) starting at each position by scanning right to left. A position with value `v` can extend any later position whose character is `≥ v`. The length at each position is 1 (itself) plus the best length among all such extensions. The overall answer length is the maximum of these per-position lengths.

Once the lengths are known, reconstruct every chain by starting at every position whose chain length equals the max. At each step, pick a later position whose chain length is exactly one less than the current remaining length and whose character is at least as large as the last picked character. Collect all reconstructed strings in a set to remove duplicates, then print them in sorted order. The
set handles lexicographic sorting automatically.

## Why It Works

1. **Right-to-left DP is correct.** When `s[rightIndex] ≥ s[leftIndex]`, the LNDS starting at `leftIndex` can adopt the LNDS starting at `rightIndex` as a suffix. Computing right-to-left guarantees every suffix length is known before the position that might use it. The `max` across all choices picks the longest extension.

2. **DFS with DP pruning visits every max-length chain exactly once per unique string.** A position `p` with length `L` is only reachable when the remaining needed length matches. The search tries every position that satisfies the `≥` constraint and the length match, so no valid chain is missed. Duplicate strings (same letters from different starting positions) are folded by the set.

3. **Lexicographic order is automatic.** `std::set<std::string>` stores strings sorted by the default `string` comparator, which is the same as lexicographic order.

| Term | Meaning |
|---|---|
| `lndsLength[i]` | Length of the longest non-decreasing subsequence starting at position `i` |
| `maxLen` | The overall answer length — the maximum of `lndsLength` |
| `currentSubsequence` | The chain being built during DFS |
| `lastPosition` | Index of the last character added to `currentSubsequence` |

Example trace for `abcbcbcd`:

| Position | Character | `lndsLength` | Extends to |
|---|---|---|---|
| 7 | d | 1 | — |
| 6 | c | 2 | 7 (d) |
| 5 | b | 3 | 6 (c d) |
| 4 | c | 3 | 6, 7 |
| 3 | b | 4 | 4, 5, 6, 7 |
| 2 | c | 4 | 4, 6, 7 |
| 1 | b | 5 | 2–7 |
| 0 | a | 6 | 1–7 |

The three max-length chains reconstructed from position 0:
- a → b (pos 1) → b (pos 3) → b (pos 5) → c (pos 6) → d (pos 7) = `abbbcd`
- a → b (pos 1) → b (pos 3) → c (pos 4) → c (pos 6) → d (pos 7) = `abbccd`
- a → b (pos 1) → c (pos 2) → c (pos 4) → c (pos 6) → d (pos 7) = `abcccd`

## Code

```cpp
    int testCases;
    cin >> testCases;
    while (testCases--) {
        string inputString;
        cin >> inputString;
        int stringLength = (int)inputString.size();
```

First IO block: reads t and each string. The `testCases--` loop ends exactly when t cases are read.

```cpp
        vector<int> lndsLength(stringLength, 1);
        for (int leftIndex = stringLength - 1; leftIndex >= 0; leftIndex--) {
            for (int rightIndex = leftIndex + 1; rightIndex < stringLength; rightIndex++) {
                if (inputString[rightIndex] >= inputString[leftIndex]) {
                    int candidate = 1 + lndsLength[rightIndex];
                    if (candidate > lndsLength[leftIndex]) {
                        lndsLength[leftIndex] = candidate;
                    }
                }
            }
        }
```

DP scan: starts at the last position (length 1) and works leftwards. For each pair `(leftIndex, rightIndex)`, if the character at `rightIndex` is at least as large, the suffix starting at `rightIndex` can follow `leftIndex`.

```cpp
        int maxLen = 0;
        for (int idx = 0; idx < stringLength; idx++) {
            if (lndsLength[idx] > maxLen) {
                maxLen = lndsLength[idx];
            }
        }
```

Scans the DP results for the global maximum: the LNDS length for the whole string.

```cpp
        set<string> allSubsequences;
        string currentSubsequence;

        auto reconstruct = [&](auto&& self, int lastPosition, int currentLen, char lastChar) -> void {
            if (currentLen == maxLen) {
                allSubsequences.insert(currentSubsequence);
                return;
            }
            for (int nextPos = lastPosition + 1; nextPos < stringLength; nextPos++) {
                if (inputString[nextPos] >= lastChar &&
                    lndsLength[nextPos] == maxLen - currentLen) {
                    currentSubsequence.push_back(inputString[nextPos]);
                    self(self, nextPos, currentLen + 1, inputString[nextPos]);
                    currentSubsequence.pop_back();
                }
            }
        };
```

A recursive lambda that extends a chain one character at a time. It only moves to a later position whose character is `≥ lastChar` and whose remaining chain length matches what is needed. When `currentLen == maxLen`, the chain is stored in the set (deduplication + sorting).

```cpp
        for (int startPos = 0; startPos < stringLength; startPos++) {
            if (lndsLength[startPos] == maxLen) {
                currentSubsequence.push_back(inputString[startPos]);
                reconstruct(reconstruct, startPos, 1, inputString[startPos]);
                currentSubsequence.pop_back();
            }
        }
```

Every position that starts a max-length chain is a valid first character of some answer string.

```cpp
        for (const string& subsequence : allSubsequences) {
            cout << subsequence << '\n';
        }
        cout << '\n';
```

The set already holds the strings in sorted order. A blank line separates test cases.

## Complexity

| Phase | Time | Space |
|---|---|---|
| DP (right-to-left) | O(n²) | O(n) for `lndsLength` |
| Reconstruction | O(k · n · L) in worst case | O(k · L) for the set of strings |
| **Total** | **O(n² + k · n · L)** | **O(n + k · L)** |

Where `n` is the string length (≤ 100), `k` is the number of max-length upsubsequences, and `L = maxLen` is their length. The DP is O(n²) because it pairs every position with every later position once. The DFS visits each path once and tests each character against all later positions (O(n) per step), so the reconstruction cost is O(k · n · L). A naive enumeration of every subsequence without DP pruning would be O(2ⁿ), which is infeasible for `n = 100`.