#include <cstdint>
#include <cstdio>
#include <cstring>

static const int MAXN = 1000;
static const uint32_t MOD = 2147483647u;

static char grid[MAXN][MAXN + 2];
static unsigned char reach_prev[MAXN];
static unsigned char reach_cur[MAXN];
static uint32_t dp_prev[MAXN];
static uint32_t dp_cur[MAXN];
static unsigned char visited[MAXN * MAXN];
static int pending[MAXN * MAXN];

int main() {
    char token[MAXN + 2];
    if (scanf("%1000s", token) != 1) {
        return 1;
    }
    int n = 0;
    if (token[0] >= '0' && token[0] <= '9') {
        for (int i = 0; token[i] != '\0'; ++i) {
            n = n * 10 + (token[i] - '0');
            if (n > MAXN) {
                n = MAXN;
                break;
            }
        }
        if (n < 1) {
            n = 1;
        }
        for (int i = 0; i < n; ++i) {
            if (scanf("%1000s", grid[i]) != 1) {
                return 1;
            }
        }
    } else {
        n = static_cast<int>(strlen(token));
        memcpy(grid[0], token, static_cast<size_t>(n) + 1);
        for (int i = 1; i < n; ++i) {
            if (scanf("%1000s", grid[i]) != 1) {
                return 1;
            }
        }
    }

    for (int i = 0; i < n; ++i) {
        for (int j = 0; j < n; ++j) {
            bool ok = false;
            if (grid[i][j] == '.') {
                if (i == 0 && j == 0) {
                    ok = true;
                } else {
                    if (i > 0 && reach_prev[j] != 0) {
                        ok = true;
                    }
                    if (j > 0 && reach_cur[j - 1] != 0) {
                        ok = true;
                    }
                }
            }
            reach_cur[j] = ok ? 1 : 0;
        }
        memcpy(reach_prev, reach_cur, static_cast<size_t>(n));
    }
    const bool monotone = reach_prev[n - 1] != 0;

    for (int i = 0; i < n; ++i) {
        for (int j = 0; j < n; ++j) {
            uint32_t value = 0;
            if (grid[i][j] == '.') {
                if (i == 0 && j == 0) {
                    value = 1;
                } else {
                    const uint32_t from_up = (i > 0) ? dp_prev[j] : 0;
                    const uint32_t from_left = (j > 0) ? dp_cur[j - 1] : 0;
                    value = from_up + from_left;
                    if (value >= MOD) {
                        value -= MOD;
                    }
                }
            }
            dp_cur[j] = value;
        }
        memcpy(dp_prev, dp_cur, static_cast<size_t>(n) * sizeof(uint32_t));
    }

    bool connected = false;
    if (!monotone) {
        int top = 0;
        pending[top++] = 0;
        visited[0] = 1;
        while (top > 0) {
            const int id = pending[--top];
            const int x = id / n;
            const int y = id % n;
            if (x == n - 1 && y == n - 1) {
                connected = true;
                break;
            }
            static const int dx[4] = {-1, 1, 0, 0};
            static const int dy[4] = {0, 0, -1, 1};
            for (int k = 0; k < 4; ++k) {
                const int nx = x + dx[k];
                const int ny = y + dy[k];
                if (nx < 0 || ny < 0 || nx >= n || ny >= n) {
                    continue;
                }
                if (grid[nx][ny] != '.') {
                    continue;
                }
                const int nid = nx * n + ny;
                if (visited[nid] != 0) {
                    continue;
                }
                visited[nid] = 1;
                pending[top++] = nid;
            }
        }
    }

    if (monotone) {
        printf("%u\n", static_cast<unsigned>(dp_prev[n - 1]));
    } else if (connected) {
        printf("THE GAME IS A LIE\n");
    } else {
        printf("INCONCEIVABLE\n");
    }
    return 0;
}
