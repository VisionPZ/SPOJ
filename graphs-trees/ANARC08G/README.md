# ANARC08G - Think I'll Buy Me a Football Team (SPOJ)

<https://www.spoj.com/problems/ANARC08G/>

## Problem

An N by N matrix (N below 1000) gives what each bank owes each other. Print `k. B A` where B is the total cash needed naively (the sum of all debts) and A is the minimum cash needed to settle everything.

| item | bound |
|---|---|
| banks N | below 1000 |
| amounts | below 1000 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
4
  0  50 100   0
150   0  20   0
  0   0   0  30
 30   0   0   0
0
```

Output:

```
1. 380 120
```

## Idea

The net balance of a bank is what it receives minus what it pays. Any settlement must move at least the total positive balance, and paying each creditor from the debtors greedily achieves it. So A is the sum of positive net balances while B is the plain sum of all entries.

## Why It Works

1. Every transfer changes one bank's balance by its amount, so the sum of positive balances can never decrease below its initial value.
2. A debtor-creditor matching settles everything with exactly that amount.
3. The naive need is the sum of all debts because each debt is paid separately.

| term | meaning |
|---|---|
| `net[i]` | received minus paid |
| `total` | sum of all entries |

## Code

```cpp
        total += amount;
        net[row] -= amount;
        net[column] += amount;
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N^2) | O(N) |

| measure | Big O |
|---|---|
| time | O(N^2) per case |
| space | O(N) |
