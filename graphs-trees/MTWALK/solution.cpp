#include <cstdio>
#include <cstring>
#include <queue>
using namespace std;

struct Cell {
    int row;
    int col;
};

const int heightRange = 111;
const int maxN = 100;
int gridSize;
int height[maxN][maxN];
int visited[maxN][maxN];
int dr[4] = {-1, 1, 0, 0};
int dc[4] = {0, 0, -1, 1};

int canReachWithDiff(int diff) {
    for (int low = 0; low + diff < heightRange; ++low) {
        int high = low + diff;
        if (height[0][0] < low || height[0][0] > high) continue;
        if (height[gridSize - 1][gridSize - 1] < low ||
            height[gridSize - 1][gridSize - 1] > high) continue;
        memset(visited, 0, sizeof(visited));
        queue<Cell> q;
        visited[0][0] = 1;
        q.push({0, 0});
        while (!q.empty()) {
            Cell cur = q.front();
            q.pop();
            if (cur.row == gridSize - 1 && cur.col == gridSize - 1) return 1;
            for (int d = 0; d < 4; ++d) {
                int nr = cur.row + dr[d];
                int nc = cur.col + dc[d];
                if (nr < 0 || nr >= gridSize || nc < 0 || nc >= gridSize) continue;
                if (visited[nr][nc]) continue;
                if (height[nr][nc] < low || height[nr][nc] > high) continue;
                visited[nr][nc] = 1;
                q.push({nr, nc});
            }
        }
    }
    return 0;
}

int main() {
    scanf("%d", &gridSize);
    for (int r = 0; r < gridSize; ++r)
        for (int c = 0; c < gridSize; ++c)
            scanf("%d", &height[r][c]);
    int left = 0;
    int right = heightRange - 1;
    int answer = heightRange - 1;
    while (left <= right) {
        int mid = (left + right) / 2;
        if (canReachWithDiff(mid)) {
            answer = mid;
            right = mid - 1;
        } else {
            left = mid + 1;
        }
    }
    printf("%d\n", answer);
    return 0;
}