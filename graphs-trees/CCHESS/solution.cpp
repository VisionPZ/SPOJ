#include <cstdio>
#include <functional>
#include <limits>
#include <queue>
#include <utility>
#include <vector>

int main() {
    const int moves[8][2] = {{2, 1},  {2, -1},  {-2, 1},  {-2, -1},
                            {1, 2},  {1, -2},  {-1, 2},  {-1, -2}};
    int a = 0;
    int b = 0;
    int c = 0;
    int d = 0;
    while (std::scanf("%d %d %d %d", &a, &b, &c, &d) == 4) {
        const int inf = std::numeric_limits<int>::max();
        std::vector<int> dist(64, inf);
        using State = std::pair<int, int>;
        std::priority_queue<State, std::vector<State>, std::greater<State>> pq;
        dist[a * 8 + b] = 0;
        pq.push({0, a * 8 + b});
        while (!pq.empty()) {
            const State top = pq.top();
            pq.pop();
            const int cost = top.first;
            const int node = top.second;
            if (cost != dist[node]) {
                continue;
            }
            const int x = node / 8;
            const int y = node % 8;
            for (const auto &move : moves) {
                const int nx = x + move[0];
                const int ny = y + move[1];
                if (nx < 0 || nx > 7 || ny < 0 || ny > 7) {
                    continue;
                }
                const int next_cost = cost + x * nx + y * ny;
                const int id = nx * 8 + ny;
                if (next_cost < dist[id]) {
                    dist[id] = next_cost;
                    pq.push({next_cost, id});
                }
            }
        }
        const int answer = dist[c * 8 + d];
        if (answer == inf) {
            std::printf("-1\n");
        } else {
            std::printf("%d\n", answer);
        }
    }
    return 0;
}
