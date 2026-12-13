#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <iostream>
#include <string>

int main() {
  std::cin.tie(nullptr);
  std::string line;
  bool started = false;
  double previousX = 0.0;
  double previousY = 0.0;
  double total = 0.0;
  while (std::getline(std::cin, line)) {
    const char* cursor = line.c_str();
    while (true) {
      const char* open = std::strchr(cursor, '(');
      if (open == nullptr) break;
      char* end = nullptr;
      const double x = std::strtod(open + 1, &end);
      if (end == open + 1) {
        cursor = open + 1;
        continue;
      }
      const char* comma = end;
      while (*comma == ' ' || *comma == '\t') comma++;
      if (*comma != ',') {
        cursor = open + 1;
        continue;
      }
      const double y = std::strtod(comma + 1, &end);
      if (end == comma + 1) {
        cursor = open + 1;
        continue;
      }
      const char* close = end;
      while (*close == ' ' || *close == '\t') close++;
      if (*close != ')') {
        cursor = open + 1;
        continue;
      }
      if (started) {
        const double deltaX = x - previousX;
        const double deltaY = y - previousY;
        total += std::sqrt(deltaX * deltaX + deltaY * deltaY);
        std::printf("The salesman has traveled a total of %.3f kilometers.\n", total);
      } else {
        started = true;
      }
      previousX = x;
      previousY = y;
      cursor = close + 1;
    }
  }
  return 0;
}
