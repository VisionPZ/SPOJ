# LLCA — Largest Labeled Common Ancestor (SPOJ)

<https://www.spoj.com/problems/LLCA/>

## Problem

A complete k-ary tree is numbered level by level, left to right, starting at 1. For two node numbers, find the biggest-numbered node that is an ancestor of both, and a node counts as its own ancestor.

Input starts with an integer T. Then T lines follow, each with three integers K, A and B. Output one line per case with the answer.

| Item | Bound |
|---|---|
| Test cases T | 1 to 100 |
| Branching K | 2 to 100 |
| Node labels A, B | 1 to 2,000,000,000 |
| Time limit | 1 s |
| Memory limit | 1536 MB |
| Source limit | 256 B |

The label bound, not the case count, sets the work: a label near two billion is only about 31 levels deep.

The sample case:

```
4
3 42 7
2 2 6
2 1 105
4 10 13
```

```
2
1
1
3
```

## Idea

The trick is that you never build the tree. Every node knows its single parent by a formula, so walk both nodes up toward the root until they meet, like two hikers on one trail walking back to the trailhead.

The parent of a node `v` in a k-ary tree is `(v - 2) / K + 1`. Because labels are handed out level by level, every node on one level has a smaller label than every node on the next. So the larger label is always the deeper node. Lift the larger label one step at a time; the first time the two are equal is the answer.

Each step costs one division, and there are at most 31 steps. The naive alternative, storing the whole tree, needs two billion nodes, which no machine can hold.

## Why It Works

1. Every node except the root has exactly one parent, `(v - 2) / K + 1`, because children are numbered left to right in blocks of K.
2. All labels on a level are smaller than all labels on the next level, so `A > B` means A is deeper than B.
3. Raising the deeper node to its parent keeps the answer the same, since the shallower node cannot be below that parent.
4. The shared ancestors of A and B form one chain, so the first node they share is the deepest one.

| Term | Meaning |
|---|---|
| `k` | K, the number of children per node |
| `a`, `b` | the two labels being lifted |
| `(v - 2) / k + 1` | parent of label `v` |

The parent formula is the only fact the program needs.

A script-traced run of the first sample case:

```
start  A=42  B=7
A>B so lift A:  A=14  B=7
A>B so lift A:  A=5  B=7
B>A so lift B:  A=5  B=2
A>B so lift A:  A=2  B=2
equal:  answer=2
```

The paths from the root are `1 2 5 14 42` and `1 2 7`, and they first share `2`, which matches the sample output.

## Code

The judge caps the source at 256 bytes, so the program is a compact C++ file of 159 bytes. `scanf` skips all whitespace, which absorbs the blank lines the statement warns about.

```cpp
#include<cstdio>
int main(){int t,k,a,b;for(scanf("%d",&t);t--;){scanf("%d%d%d",&k,&a,&b);while(a!=b){if(a>b)a=(a-2)/k+1;else b=(b-2)/k+1;}printf("%d\n",a);}}
```

**Ancestor walk.** The middle loop lifts the larger label until the two labels match.

```cpp
while(a!=b){if(a>b)a=(a-2)/k+1;else b=(b-2)/k+1;}
```

Each iteration strictly lowers one label, so the loop ends. For K at least 2 the depth is at most 31, so the loop runs at most 31 times per case. Integer division truncates toward zero, and for `v = 1` it gives `(1 - 2) / k + 1 = 1`, so the root maps to itself.

## Complexity

Every case does one bounded walk, and the input is read in one pass.

| Phase | Time | Space |
|---|---|---|
| Input read | one pass over input bytes | input bytes |
| Per case | at most 31 lifts | O(1) |
| Output | one buffered write per block | block buffer |

The depth D is about `log_K(2e9)`, so D is at most 31.

| Measure | Big O |
|---|---|
| Time | O(T · log V) |
| Space | O(input bytes) |

Storing the tree instead would cost O(V) space with V up to two billion, so the formula walk wins by a wide margin.
