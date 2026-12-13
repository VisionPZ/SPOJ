#include <algorithm>
#include <cstdio>
#include <deque>
#include <utility>

int main() {
    int n = 0;
    int m = 0;
    int j = 0;
    while (std::scanf("%d %d %d", &n, &m, &j) == 3) {
        char grid[40][41];
        bool complete = true;
        for (int r = 0; r < n; ++r) {
            if (std::scanf("%40s", grid[r]) != 1) {
                complete = false;
                break;
            }
        }
        if (!complete) {
            return 0;
        }
        const int inf = 1 << 20;
        int dist[40][40];
        for (int r = 0; r < n; ++r) {
            for (int c = 0; c < m; ++c) {
                dist[r][c] = inf;
            }
        }
        std::deque<std::pair<int, int>> pending;
        for (int r = 0; r < n; ++r) {
            for (int c = 0; c < m; ++c) {
                if (grid[r][c] == '@') {
                    dist[r][c] = 0;
                    pending.push_back({r, c});
                }
            }
        }
        const int dr[4] = {-1, 1, 0, 0};
        const int dc[4] = {0, 0, -1, 1};
        while (!pending.empty()) {
            const std::pair<int, int> cell = pending.front();
            pending.pop_front();
            const int r = cell.first;
            const int c = cell.second;
            for (int k = 0; k < 4; ++k) {
                const int nr = r + dr[k];
                const int nc = c + dc[k];
                if (nr < 0 || nr >= n || nc < 0 || nc >= m || grid[nr][nc] == '#') {
                    continue;
                }
                const int step = grid[nr][nc] == 's' ? 1 : 0;
                if (dist[r][c] + step < dist[nr][nc]) {
                    dist[nr][nc] = dist[r][c] + step;
                    if (step == 0) {
                        pending.push_front({nr, nc});
                    } else {
                        pending.push_back({nr, nc});
                    }
                }
            }
        }
        int best = inf;
        for (int r = 0; r < n; ++r) {
            for (int c = 0; c < m; ++c) {
                if (grid[r][c] == 'x') {
                    best = std::min(best, dist[r][c]);
                }
            }
        }
        std::printf("%s\n", best != inf && 2 * best <= j ? "SUCCESS" : "IMPOSSIBLE");
    }
    return 0;
}
