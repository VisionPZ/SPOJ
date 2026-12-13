#include <cstdio>

static char grid[1000001];
static int pending[1000000];

static long long gcd64(long long a, long long b) {
    while (b != 0) {
        long long remainder = a % b;
        a = b;
        b = remainder;
    }
    return a;
}

int main() {
    int cases;
    if (std::scanf("%d", &cases) != 1) return 0;
    for (int tc = 0; tc < cases; ++tc) {
        int rows, cols;
        if (std::scanf("%d %d", &rows, &cols) != 2) return 0;
        for (int r = 0; r < rows; ++r) {
            if (std::scanf("%s", grid + r * cols) != 1) return 0;
        }
        long long numerator = 0;
        for (int start = 0; start < rows * cols; ++start) {
            if (grid[start] != '#') continue;
            int top = 0;
            grid[start] = '~';
            pending[top++] = start;
            long long size = 0;
            while (top > 0) {
                int cur = pending[--top];
                ++size;
                int r = cur / cols;
                int c = cur - r * cols;
                if (r > 0 && grid[cur - cols] == '#') {
                    grid[cur - cols] = '~';
                    pending[top++] = cur - cols;
                }
                if (r + 1 < rows && grid[cur + cols] == '#') {
                    grid[cur + cols] = '~';
                    pending[top++] = cur + cols;
                }
                if (c > 0 && grid[cur - 1] == '#') {
                    grid[cur - 1] = '~';
                    pending[top++] = cur - 1;
                }
                if (c + 1 < cols && grid[cur + 1] == '#') {
                    grid[cur + 1] = '~';
                    pending[top++] = cur + 1;
                }
            }
            numerator += size * size;
        }
        long long denominator = (long long)rows * cols;
        long long divisor = gcd64(numerator, denominator);
        numerator /= divisor;
        denominator /= divisor;
        if (denominator == 1) {
            std::printf("%lld\n", numerator);
        } else {
            std::printf("%lld / %lld\n", numerator, denominator);
        }
    }
    return 0;
}
