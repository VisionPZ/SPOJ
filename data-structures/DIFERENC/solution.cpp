#include <cstdio>
#include <vector>

int main() {
    int n;
    if (std::scanf("%d", &n) != 1) return 0;
    std::vector<long long> values(n);
    for (int i = 0; i < n; ++i) {
        if (std::scanf("%lld", &values[i]) != 1) return 0;
    }
    std::vector<int> stack(n);
    std::vector<int> previousGreater(n), nextGreaterEqual(n);
    std::vector<int> previousLess(n), nextLessEqual(n);
    int top = 0;
    for (int i = 0; i < n; ++i) {
        while (top > 0 && values[stack[top - 1]] <= values[i]) --top;
        previousGreater[i] = top > 0 ? stack[top - 1] : -1;
        stack[top++] = i;
    }
    top = 0;
    for (int i = n - 1; i >= 0; --i) {
        while (top > 0 && values[stack[top - 1]] < values[i]) --top;
        nextGreaterEqual[i] = top > 0 ? stack[top - 1] : n;
        stack[top++] = i;
    }
    top = 0;
    for (int i = 0; i < n; ++i) {
        while (top > 0 && values[stack[top - 1]] >= values[i]) --top;
        previousLess[i] = top > 0 ? stack[top - 1] : -1;
        stack[top++] = i;
    }
    top = 0;
    for (int i = n - 1; i >= 0; --i) {
        while (top > 0 && values[stack[top - 1]] > values[i]) --top;
        nextLessEqual[i] = top > 0 ? stack[top - 1] : n;
        stack[top++] = i;
    }
    unsigned long long sumMaximum = 0;
    unsigned long long sumMinimum = 0;
    for (int i = 0; i < n; ++i) {
        unsigned long long value = static_cast<unsigned long long>(values[i]);
        sumMaximum += value * static_cast<unsigned long long>(i - previousGreater[i]) *
                      static_cast<unsigned long long>(nextGreaterEqual[i] - i);
        sumMinimum += value * static_cast<unsigned long long>(i - previousLess[i]) *
                      static_cast<unsigned long long>(nextLessEqual[i] - i);
    }
    std::printf("%llu\n", sumMaximum - sumMinimum);
    return 0;
}
