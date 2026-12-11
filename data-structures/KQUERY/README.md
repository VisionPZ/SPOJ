# KQUERY - K-query (SPOJ)

<https://www.spoj.com/problems/KQUERY/>

## Problem

Given n numbers and q queries (i, j, k), count the elements greater than k in
a[i..j]. n <= 30000, q <= 200000, values up to 10^9.

| item | bound |
|---|---|
| n | 30000 |
| q | 200000 |
| values and k | 1 to 10^9 |

Sample:

```
5
5 1 2 3 4
3
2 4 1
4 4 4
1 5 2
```

Output:

```
2
0
3
```

## Idea

Sort the queries by k descending and the array elements by value descending.
Sweep the queries: before answering, insert every element with value > k into a
Fenwick tree indexed by position. The answer is then the range sum over [i, j].

## Why It Works

1. For a fixed query, exactly the elements greater than k are active.
2. A Fenwick tree returns prefix counts in O(log n), so a range count is two
   prefix sums.
3. Processing queries in decreasing k only ever adds elements, so each element
   is inserted once.
4. Answers are stored by query index and printed in input order.

| term | meaning |
|---|---|
| `elements` | (value, position) pairs sorted by value |
| `threshold` | the query's k |

## Code

```cpp
void add(int position) {
  for (; position <= size; position += position & -position) tree[position]++;
}

int prefix(int position) {
  int total = 0;
  for (; position > 0; position -= position & -position)
    total += tree[position];
  return total;
}
```

```cpp
  for (const Query &query : queries) {
    while (pointer < size && elements[pointer].value > query.threshold) {
      add(elements[pointer].position);
      pointer++;
    }
    answers[query.index] = prefix(query.right) - prefix(query.left - 1);
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| sorting | O((n + q) log(n + q)) | O(n + q) |
| sweep | O((n + q) log n) | O(n + q) |
| total | O((n + q) log(n + q)) | O(n + q) |

| measure | Big O |
|---|---|
| time | O((n + q) log(n + q)) |
| space | O(n + q) |
