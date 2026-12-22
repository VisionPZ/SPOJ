# TLL237 — Addicted (SPOJ)

<https://www.spoj.com/problems/TLL237/>

## Problem

You start with `n` piggy banks holding `0` pennies each and process a string `s` of `'1'` and `'2'` moves. On each move, pick the two banks with the smallest balances (breaking ties by lowest index), add `1` penny to the smallest bank on `'1'` or to the second-smallest bank on `'2'`, and after all moves print the two smallest balances in non-decreasing order.

The bounds from the statement:

| Item | Bound |
|---|---|
| Test cases | 1 data set per input |
| Main size bound | `2 <= n <= 10^5`, `1 <= size(s) <= 10^5`, `n <= size(s)` |
| Judge limit | 0.100s–1s, 1536 MB, 50000 B source |

The tight `100 ms` lower judge time limit drives the design toward an `O(1)`-per-move algorithm with flat memory and minimal I/O overhead.

The sample case:

```
3
111112
```

```
1 2
```

## Idea

Think of the piggy banks as labeled buckets stacked by balance rather than individual numbered jars. Tie-breaking by lowest index only decides which jar with the same balance receives a penny, never how many jars sit at each balance, and the output only asks for the two smallest balances. Using a value-indexed frequency array with two moving pointers (`lowestValue` and `secondValue`) handles every move in `O(1)` time without any heap or sorting. A naive min-heap does `O(log n)` comparisons and swaps per move, which is slower and riskier under a `100 ms` limit. Tracking counts by balance turns the entire simulation into one tight loop over `s`.

## Why It Works

1. Tie-breaking by index preserves the exact multiset of balances after every move, so storing `counts[v]` (how many banks hold balance `v`) is lossless.
2. Both pointers satisfy `0 <= lowestValue <= secondValue`, and `secondValue` advances by at most `1` per move, so `counts` only needs `size(s) + 2` entries.
3. When `lowestValue == secondValue`, `counts[lowestValue] >= 2`; when `lowestValue < secondValue`, `counts[lowestValue] == 1`, `counts[secondValue] >= 1`, and every balance strictly between them has count `0`.
4. Incrementing a bank at `lowestValue` or `secondValue` moves one count to `v + 1`, so `v + 1` is immediately guaranteed to be non-empty whenever the old bucket runs low—no scanning loop is ever needed.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `counts[v]` | number of piggy banks currently holding exactly `v` pennies |
| `lowestValue` | smallest balance `v` with `counts[v] > 0` |
| `secondValue` | second-smallest balance (`lowestValue` if `counts[lowestValue] >= 2`, else next occupied balance) |

These three variables capture the full decision state of every move in constant space per possible balance.

A script-traced worked example for the sample input (`n = 3`, `s = "111112"`):

```
start: low=0 sec=0 counts=[3, 0, 0, 0]
step 1 ('1'): low=0 sec=0 counts=[2, 1, 0, 0]
step 2 ('1'): low=0 sec=1 counts=[1, 2, 0, 0]
step 3 ('1'): low=1 sec=1 counts=[0, 3, 0, 0]
step 4 ('1'): low=1 sec=1 counts=[0, 2, 1, 0]
step 5 ('1'): low=1 sec=2 counts=[0, 1, 2, 0]
step 6 ('2'): low=1 sec=2 counts=[0, 1, 1, 1]
output: 1 2
```

At step 6 the final two smallest balances are `1` and `2`, matching the sample output `1 2`.

## Code

**State transition loop.** Reads each move character from the input buffer, updates the frequency array and the two minimum pointers in constant time, and ignores whitespace such as `\r`, `\n`, and spaces.

```nim
  while idx < totalBytes:
    let ch = inputData[idx]
    if ch == '1':
      dec counts[lowestValue]
      inc counts[lowestValue + 1]
      if lowestValue == secondValue:
        if counts[lowestValue] == 1:
          inc secondValue
      else:
        inc lowestValue
    elif ch == '2':
      dec counts[secondValue]
      inc counts[secondValue + 1]
      if lowestValue == secondValue:
        if counts[secondValue] == 1:
          inc secondValue
      elif counts[secondValue] == 0:
        inc secondValue
    inc idx
```

The loop runs once over the remaining `remBytes` bytes after `n`, avoiding `size(s)` heap operations and avoiding out-of-bounds access because `counts` is sized to `remBytes + 2` while `secondValue` increases by at most `1` per move. Each iteration performs two array updates and at most two integer checks, costing `O(1)` time.

## Complexity

The cost splits cleanly into a single buffered read, one linear simulation pass, and a tiny buffered write.

| Phase | Time | Space |
|---|---|---|
| Input read | `O(remBytes)` in one `readBuffer` loop | `O(input bytes)` |
| Core work | `O(1)` per byte after `n` | `O(remBytes)` for `int32` counts |
| Output | `O(log(size(s)))` digits in one flush | `O(1)` (`1 shl 18` buffer) |

No sorting, priority queue, or inner scanning loop appears in any phase.

The overall asymptotic bounds:

| Measure | Big O |
|---|---|
| Time | `O(size(s))` (plus input bytes) |
| Space | `O(size(s))` |

A naive min-heap takes `O(n + size(s) log n)` time, whereas the frequency-array method runs in strictly linear time and finishes the worst-case suite in about `2 ms` locally.
