# ADAQUEUE - Ada and Queue (SPOJ)

<https://www.spoj.com/problems/ADAQUEUE/>

## Problem

Process up to 10^6 commands on a queue: `back` and `front` print and remove from that end, `reverse` reverses the queue, `push_back N` and `toFront N` add. An empty removal prints `No job for Ada?`.

| item | bound |
|---|---|
| commands Q | up to 10^6 |
| values N | 0 to 100 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
15
toFront 93
front
back
reverse
back
reverse
toFront 80
push_back 53
push_back 50
front
front
reverse
push_back 66
reverse
front
```

Output:

```
93
No job for Ada?
No job for Ada?
80
53
66
```

## Idea

Keep a deque and a boolean `reversed`. Every front/back/push operation reads the flag, acts on the corresponding physical end, and `reverse` just flips the flag.

## Why It Works

1. Reversing a deque is equivalent to flipping the meaning of its two ends.
2. All operations are expressed through that meaning, so no element ever moves.
3. A single flip costs O(1) instead of O(n), which matters for a million commands.

| term | meaning |
|---|---|
| `items` | the physical deque |
| `reversed` | whether logical order is reversed |

## Code

```cpp
    } else if (std::strcmp(command, "front") == 0 || std::strcmp(command, "back") == 0) {
      const bool fromFront = (std::strcmp(command, "front") == 0) != reversed;
      if (items.empty()) {
        std::printf("No job for Ada?\n");
      } else if (fromFront) {
        std::printf("%d\n", items.front());
        items.pop_front();
      } else {
        std::printf("%d\n", items.back());
        items.pop_back();
      }
    } else {
```

## Complexity

| phase | time | space |
|---|---|---|
| one command | O(1) | O(1) |
| all commands | O(Q) | O(Q) |

| measure | Big O |
|---|---|
| time | O(Q) |
| space | O(Q) |
