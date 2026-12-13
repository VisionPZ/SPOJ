#include <cstdio>
#include <vector>

static const long long MODULO = 10000007;

static long long countInversions(std::vector<int>& values,
                                 std::vector<int>& buffer,
                                 int low, int high) {
    if (high - low <= 1) {
        return 0;
    }
    int middle = low + (high - low) / 2;
    long long total = countInversions(values, buffer, low, middle) +
                      countInversions(values, buffer, middle, high);
    int left = low;
    int right = middle;
    int out = low;
    while (left < middle && right < high) {
        if (values[left] <= values[right]) {
            buffer[out++] = values[left++];
        } else {
            buffer[out++] = values[right++];
            total += middle - left;
        }
    }
    while (left < middle) {
        buffer[out++] = values[left++];
    }
    while (right < high) {
        buffer[out++] = values[right++];
    }
    for (int index = low; index < high; ++index) {
        values[index] = buffer[index];
    }
    return total;
}

int main() {
    int testCount;
    if (std::scanf("%d", &testCount) != 1) {
        return 1;
    }
    for (int test = 1; test <= testCount; ++test) {
        int size;
        if (std::scanf("%d", &size) != 1) {
            return 1;
        }
        std::vector<int> values(size);
        std::vector<int> buffer(size);
        for (int index = 0; index < size; ++index) {
            if (std::scanf("%d", &values[index]) != 1) {
                return 1;
            }
        }
        long long swaps = countInversions(values, buffer, 0, size);
        std::printf("Case %d: %lld\n", test, swaps % MODULO);
    }
    return 0;
}
