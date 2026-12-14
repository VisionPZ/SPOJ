#include <cstdio>
#include <cstring>
#include <queue>

struct State {
    int row;
    int col;
    int time;
};

int main() {
    int rows = 0;
    int cols = 0;
    int patterns = 0;
    int caseNumber = 0;
    static char maze[10][20][21];
    static bool seen[10][20][20];
    static const int dr[5] = {-1, 1, 0, 0, 0};
    static const int dc[5] = {0, 0, -1, 1, 0};
    while (std::scanf("%d %d %d", &rows, &cols, &patterns) == 3) {
        if (rows == 0 && cols == 0 && patterns == 0) {
            break;
        }
        bool complete = true;
        for (int p = 0; p < patterns; ++p) {
            for (int r = 0; r < rows; ++r) {
                if (std::scanf("%20s", maze[p][r]) != 1) {
                    complete = false;
                }
            }
        }
        if (!complete) {
            break;
        }
        ++caseNumber;
        std::memset(seen, 0, sizeof(seen));
        std::queue<State> pending;
        int answer = -1;
        if (maze[0][0][0] == '0') {
            seen[0][0][0] = true;
            pending.push(State{0, 0, 0});
        }
        while (!pending.empty()) {
            State current = pending.front();
            pending.pop();
            if (current.row == rows - 1 && current.col == cols - 1) {
                answer = current.time;
                break;
            }
            int nextTime = current.time + 1;
            int phase = nextTime % patterns;
            for (int d = 0; d < 5; ++d) {
                int nr = current.row + dr[d];
                int nc = current.col + dc[d];
                if (nr < 0 || nr >= rows || nc < 0 || nc >= cols) {
                    continue;
                }
                if (maze[phase][nr][nc] == '1' || seen[phase][nr][nc]) {
                    continue;
                }
                seen[phase][nr][nc] = true;
                pending.push(State{nr, nc, nextTime});
            }
        }
        if (answer < 0) {
            std::printf("Case %d: Luke and Leia cannot escape.\n", caseNumber);
        } else {
            std::printf("Case %d: Luke and Leia can escape in %d steps.\n", caseNumber, answer);
        }
    }
    return 0;
}
