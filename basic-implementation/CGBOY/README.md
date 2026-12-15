# CGBOY - CGPA Boy (SPOJ)

<https://www.spoj.com/problems/CGBOY/>

## Problem

A student is in semester N with current CGPA C. Every semester carries the same number of credits and he scores 4.00 in all remaining semesters. What is his CGPA after graduating at the end of semester 8?

| item | bound |
|---|---|
| cases T | up to 1000 |
| semester N | 1 to 8 |
| CGPA C | 0.00 to 4.00 |

Sample:

```
5
3 3.95
4 4.00
5 2.56
1 0.00
8 3.98
```

Output:

```
3.99
4.00
3.28
4.00
3.98
```

## Idea

Being in semester N means N-1 semesters are already completed, so the current CGPA C is the average of N-1 semesters. The remaining 9-N semesters each add 4.00. The final CGPA is the weighted average

`(C*(N-1) + 4.00*(9-N)) / 8`

printed with two decimals.

## Why It Works

1. All semesters have equal credits, so the CGPA is the plain mean of the semester grade points.
2. The N-1 completed semesters contribute a total of `C*(N-1)`.
3. The 9-N remaining semesters contribute `4.00` each, for `4.00*(9-N)` in total.
4. Dividing the grand total by 8 semesters gives the graduating CGPA.
5. Two decimals are produced by standard rounding: the sample `8 3.98` gives 3.9825 and prints 3.98, so it is rounding rather than ceiling.

| term | meaning |
|---|---|
| `semester` | N, current semester |
| `cgpa` | C, CGPA so far |
| `finalCgpa` | graduating CGPA |

## Code

```cpp
    if (std::scanf("%d %lf", &semester, &cgpa) != 2) return 0;
```

```cpp
    double finalCgpa = ((semester - 1) * cgpa + (9 - semester) * 4.0) / 8.0;
    std::printf("%.2f\n", finalCgpa);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(1) | O(1) |

| measure | Big O |
|---|---|
| time | O(T) |
| space | O(1) |
