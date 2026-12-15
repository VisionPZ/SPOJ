#include <cstdio>

static char stack[100005];

static bool valid(const char* text) {
  int top = 0;
  for (int index = 0; text[index] != '\0'; index++) {
    char symbol = text[index];
    if (symbol == '(' || symbol == '[' || symbol == '{' || symbol == '<') {
      stack[top++] = symbol;
      continue;
    }
    char wanted;
    if (symbol == ')') wanted = '(';
    else if (symbol == ']') wanted = '[';
    else if (symbol == '}') wanted = '{';
    else if (symbol == '>') wanted = '<';
    else return false;
    if (top == 0 || stack[top - 1] != wanted) return false;
    top--;
  }
  return top == 0;
}

int main() {
  char text[100005];
  while (std::scanf("%100004s", text) == 1) {
    std::printf("%s\n", valid(text) ? "Yes" : "No");
  }
  return 0;
}
