# SPIKES - Spiky Mazes (SPOJ)

<https://www.spoj.com/problems/SPIKES/>

## Problem

Jarmtin must enter a maze through an `@`, reach the treasure `x` and come back out alive. `#` are walls, `.` are safe tiles and `s` are spikes; he can avoid spikes `j` times in total. The maze is surrounded by walls, and the input holds test cases until EOF.

| item | bound |
|---|---|
| rows n | 2 to 40 |
| columns m | 2 to 40 |
| spike avoids j | 0 to 20 |
| test cases | until EOF |

Sample:

```
3 3 2
#@#
#s#
#x#
```

Output:

```
SUCCESS
```

## Idea

Every spike stepped on costs one avoid, on the way in and again on the way out. Run a 0-1 BFS from all entrances at once, where entering a spike tile costs 1 and any other open tile costs 0, and let `d` be the cheapest cost to reach the treasure. The round trip costs `2*d`, so the answer is SUCCESS exactly when `2*d <= j`.

## Why It Works

1. The maze is static, so the cheapest way in and the cheapest way out are independent and both equal `d`; the round trip costs exactly `2*d`.
2. A 0-1 BFS with a deque keeps all distances exact: a zero-cost move goes to the front, a spike move to the back, which is Dijkstra's order for weights 0 and 1.
3. Multiple entrances are handled by seeding every `@` with distance 0, which is the minimum over all entry choices.
4. If `x` is unreachable its distance stays at infinity and the answer is IMPOSSIBLE, as it is when `2*d > j`.

| term | meaning |
|---|---|
| `dist[r][c]` | fewest spikes on any entrance-to-cell walk |
| `best` | fewest spikes on any entrance-to-treasure walk |
| `j` | total spike avoids for the round trip |

## Code

```cpp
                const int step = grid[nr][nc] == 's' ? 1 : 0;
                if (dist[r][c] + step < dist[nr][nc]) {
                    dist[nr][nc] = dist[r][c] + step;
                    if (step == 0) {
                        pending.push_front({nr, nc});
                    } else {
                        pending.push_back({nr, nc});
                    }
                }
```

```cpp
        std::printf("%s\n", best != inf && 2 * best <= j ? "SUCCESS" : "IMPOSSIBLE");
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(n*m) | O(n*m) |
| whole input | O(total tiles) | O(n*m) |

| measure | Big O |
|---|---|
| time | linear in the input |
| space | O(n*m) |
