# BLKEK - Kek (SPOJ)

<https://www.spoj.com/problems/BLKEK/>

## Problem

For each of N messages (N up to 1000, each up to 2000 uppercase letters), count the ways to pick a subsequence "KEK": three positions i < j < k with K, E, K.

| item | bound |
|---|---|
| messages N | up to 1000 |
| message length | up to 2000 |
| answer | fits in 64 bits |

Sample:

```
3
BUKAHEHELAPAK
KEKEK
KKE
```

Output:

```
2
4
0
```

## Idea

Scan each message once, keeping the number of "K" subsequences and the number of "KE" subsequences seen so far. A new K closes one "KEK" for every existing "KE", and a new E extends every existing "K".

## Why It Works

1. Every "KEK" ends at its final K, and every "KE" before that K forms a distinct one, so adding `pairs` on K counts each exactly once.
2. Every "KE" ends at its E, and every K before that E forms a distinct one, so adding `singles` on E counts each exactly once.
3. Processing left to right guarantees only earlier positions contribute, which is exactly the subsequence order i < j < k.
4. The counters are sums of these exact counts, so the final `triples` is the total number of "KEK" subsequences.

| term | meaning |
|---|---|
| `singles` | number of "K" subsequences so far |
| `pairs` | number of "KE" subsequences so far |
| `triples` | number of "KEK" subsequences so far |

## Code

```cpp
    char message[2005];
    if (std::scanf("%2004s", message) != 1) return 0;
```

```cpp
      if (*letter == 'K') {
        triples += pairs;
        singles += 1;
      } else if (*letter == 'E') {
        pairs += singles;
      }
```

```cpp
    std::printf("%lld\n", triples);
```

## Complexity

| phase | time | space |
|---|---|---|
| one message | O(length) | O(1) |
| all messages | O(total input) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the input |
| space | O(1) |
