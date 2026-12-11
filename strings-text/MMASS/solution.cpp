#include <cstdio>

int main() {
    char formula[128];
    if (std::scanf("%127s", formula) != 1) {
        return 0;
    }
    int stack[128];
    int top = 0;
    for (int index = 0; formula[index] != '\0'; ++index) {
        char symbol = formula[index];
        if (symbol == '(') {
            stack[top++] = -1;
        } else if (symbol == ')') {
            int group = 0;
            while (stack[top - 1] != -1) {
                group += stack[--top];
            }
            --top;
            int multiplier = 1;
            if (formula[index + 1] >= '2' && formula[index + 1] <= '9') {
                multiplier = formula[index + 1] - '0';
                ++index;
            }
            stack[top++] = group * multiplier;
        } else {
            int mass = symbol == 'H' ? 1 : symbol == 'C' ? 12 : 16;
            int multiplier = 1;
            if (formula[index + 1] >= '2' && formula[index + 1] <= '9') {
                multiplier = formula[index + 1] - '0';
                ++index;
            }
            stack[top++] = mass * multiplier;
        }
    }
    int total = 0;
    while (top > 0) {
        total += stack[--top];
    }
    std::printf("%d\n", total);
    return 0;
}
