# ACPC10C - Normalized Form (SPOJ)

<https://www.spoj.com/problems/ACPC10C/>

## Problem

Evaluate an AND/OR tree written as a parenthesized boolean expression. Each test case is one line of the form `( E1 E2 ... En )` with `n > 0`, where every `Ei` is `T`, `F` or a nested expression. The deepest tree level is an AND level and levels alternate AND/OR upward. The dummy line `()` ends the input. For each case print `k. true` or `k. false`.

| item | bound |
|---|---|
| line length | 32000 characters |
| judge limit | 1000 ms, 1536 MB, source limit 50000 B |

Sample input:

```
((F(TF))(TF))
(TFT)
((TFT)T)
()
```

Sample output:

```
1. false
2. false
3. true
```

## Idea

The operator of a node depends only on its level and the maximum depth `D` of the whole expression: the deepest level is AND and parity alternates upward. Scan the line once to find `D`, then evaluate bottom-up with an explicit stack whose frames carry both readings of their children, `allTrue` (AND of the subtree) and `anyTrue` (OR of the subtree). When a frame closes at 0-based level `L`, it is an AND node exactly when `D - L - 1` is even, so the frame commits to `allTrue` or `anyTrue` accordingly and folds the value into its parent.

| term | meaning |
|---|---|
| `D` | maximum parenthesis depth on the line |
| `L` | 0-based level of the frame being closed |
| `allTrue` | frame value if this level is AND |
| `anyTrue` | frame value if this level is OR |

## Why It Works

1. Alternation fixes every level's operator from parity alone once `D` is known: level `L` has depth `L + 1`, and AND holds when `(D - (L + 1))` is even.
2. A frame keeps both candidate values, so no decision depends on an unknown ancestor.
3. Closing frames in input order is exactly a post-order traversal, so each child contributes to its parent before the parent is resolved.
4. The explicit stack makes the depth bounded by 16000 frames instead of the call stack, so a legal 32000-character line cannot overflow.

## Code

```cpp
    for (char c : expression) {
        if (c == '(') {
            ++depth;
            if (depth > maxDepth) {
                maxDepth = depth;
            }
        } else if (c == ')') {
            --depth;
        }
    }
```

```cpp
            const int level = static_cast<int>(allTrue.size()) - 1;
            const bool isAnd = (maxDepth - level - 1) % 2 == 0;
            const bool result = isAnd ? allTrue.back() != 0 : anyTrue.back() != 0;
            allTrue.pop_back();
            anyTrue.pop_back();
            if (allTrue.empty()) {
                value = result;
            } else if (result) {
                anyTrue.back() = 1;
            } else {
                allTrue.back() = 0;
            }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(L) | O(D) |

| measure | Big O |
|---|---|
| time | linear in the line length L |
| space | O(D), the nesting depth |
