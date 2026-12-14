#include <cstdio>
#include <iostream>
#include <string>

int main() {
  int caseCount = 0;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  std::string line;
  if (!std::getline(std::cin, line)) return 0;
  for (int caseIndex = 0; caseIndex < caseCount; caseIndex++) {
    if (!std::getline(std::cin, line)) return 0;
    std::string compact;
    for (char ch : line) {
      if (ch != ' ' && ch != '\t' && ch != '\r') compact.push_back(ch);
    }
    std::size_t equals = compact.find('=');
    std::string left = equals == std::string::npos ? compact : compact.substr(0, equals);
    long long coefficient[3] = {0, 0, 0};
    std::size_t position = 0;
    while (position < left.size()) {
      long long sign = 1;
      if (left[position] == '+' || left[position] == '-') {
        if (left[position] == '-') sign = -1;
        position++;
      }
      long long value = 0;
      bool hasDigits = false;
      while (position < left.size() && left[position] >= '0' && left[position] <= '9') {
        value = value * 10 + (left[position] - '0');
        hasDigits = true;
        position++;
      }
      if (!hasDigits) value = 1;
      int power = 0;
      while (position < left.size() && left[position] != '+' && left[position] != '-') {
        if (left[position] == 'x' || left[position] == 'X') power++;
        position++;
      }
      coefficient[power] += sign * value;
    }
    long long discriminant =
        coefficient[1] * coefficient[1] - 4 * coefficient[2] * coefficient[0];
    if (discriminant == 0) {
      std::printf("Equal roots.\n");
    } else if (discriminant < 0) {
      std::printf("Imaginary roots.\n");
    } else {
      std::printf("Distinct real roots.\n");
    }
  }
  return 0;
}
