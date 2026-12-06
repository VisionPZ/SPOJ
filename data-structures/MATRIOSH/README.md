# MATRIOSH — Generalized Matrioshkas (SPOJ)

<https://www.spoj.com/problems/MATRIOSH>

## Problem

A sequence of nonzero integers describes a set of nesting toys. Each toy with size `k` appears twice in the sequence: first as `-k` (opening), later as `k` (closing), like a bracket pair. Toys inside another toy are placed between its opening and closing markers. A sequence is valid when the toy pairs are properly nested (no crossing boundaries) and for every toy `m`, the sum of sizes of the toys it directly contains is strictly less than `m`.

**Input.** Several test cases, one per line. Each line is a sequence of nonzero integers separated by spaces. Absolute values are below `10^7`. Lines may be empty.

**Output.** For each test case, a line with `:-) Matrioshka!` if the sequence is valid, or `:-( Try again.` if not.

| Constraint | Value |
|---|---|
| Test cases per input | several (no explicit bound) |
| Values per test case | no explicit bound |
| |value| | < 10^7 |
| Time limit | 1 s (estimated from cluster) |
| Memory limit | 1536 MB |
| Source limit | 50000 B |
| Language | Nim (0.19.4) |

**Sample input**

```
-9 -7 -2 2 -3 -2 -1 1 2 3 7 9
-9 -7 -2 2 -3 -1 -2 2 1 3 7 9
-9 -7 -2 2 -3 -1 -2 3 2 1 7 9
-100 -50 -6 6 50 100
-100 -50 -6 6 45 100
-10 -5 -2 2 5 -4 -3 3 4 10
-9 -5 -2 2 5 -4 -3 3 4 9
```

**Sample output**

```
:-) Matrioshka!
:-( Try again.
:-( Try again.
:-) Matrioshka!
:-( Try again.
:-) Matrioshka!
:-( Try again.
```

## Idea

A matrioshka is a bracket-matching problem with a size constraint. Treat each negative number as an opening bracket and its matching positive as a closing bracket. Walk the sequence with a stack that stores the size of each open toy plus the running sum of its directly contained children. When a toy closes, the sum of its children must be strictly less than the toy's own size. If the stack is empty at the end and every close passed the check, the sequence is valid.

This is a single-pass O(N) algorithm, one integer at a time. A naive approach that builds nested tree structures and sums recursively is also O(N) but uses more memory and complicates the crossing check.

## Why It Works

1. **Nesting mirrors bracket structure.** Each toy `k` appears as `-k` (open) then `k` (close). A stack matches opens to closes in the natural order — the most recent open that hasn't closed yet. Crossing pairs would leave the wrong value on top of the stack when a close appears.

2. **Sum constraint at close time.** While a toy is open, every child toy that opens and closes inside it adds its size to the open toy's running sum. When a close arrives for a toy with size `m`, the accumulated sum is the total size of toys it directly contains. The check `sum < m` guarantees the container fits its contents.

3. **Crossing detection.** A close value `k` when the top of the stack has a different size `p ≠ k` means the pairs cross, which is invalid — a toy cannot contain parts of another toy.

## Code

```nim
while scanPos < inputData.len:
  stackDepth = 0
  var valid = true
```

Read the entire input into one buffer, then parse integers with a hand digit scanner. For each test case (each line), reset the stack and start scanning.

```nim
    if value < 0:
      let toySize = -value
      sizeStack[stackDepth] = toySize
      sumStack[stackDepth] = 0
      stackDepth += 1
```

A negative value opens a new toy. Push its size onto the size stack and start its child sum at zero.

```nim
    else:
      if stackDepth == 0 or sizeStack[stackDepth - 1] != value:
        valid = false
      else:
        stackDepth -= 1
        if sumStack[stackDepth] >= value:
          valid = false
        else:
          if stackDepth > 0:
            sumStack[stackDepth - 1] += value
```

A positive value closes a toy. If the stack is empty or the top size does not match, the nesting is crossed. Otherwise pop the toy and check the sum constraint. If valid, add the toy's size to its parent's sum.

```nim
  if valid and stackDepth == 0:
    writeString(":-) Matrioshka!\n")
  else:
    writeString(":-( Try again.\n")
```

A test case passes when the stack is empty at end of line and no constraint was violated.

## Complexity

**Time.** O(N) — one pass through the sequence, each integer pushed or popped once. Every operation is constant time: array access, integer comparison, addition. Total time scales linearly with the total number of values across all test cases.

**Space.** O(D) where D is the maximum nesting depth of any toy in a single test case. The two fixed-size arrays (`sizeStack` and `sumStack`) hold at most the deepest nesting. For depth under 500,000 the arrays take under 8 MB. A naive approach that builds a tree for each test case would need O(N) space per test case.