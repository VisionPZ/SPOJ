#include <algorithm>
#include <cstddef>
#include <cstdio>
#include <string>

static char recognize(const std::string& top, const std::string& mid,
                      const std::string& bot, std::size_t base) {
  const char topBar = top[base + 1];
  const char midLeft = mid[base];
  const char midBar = mid[base + 1];
  const char midRight = mid[base + 2];
  const char botLeft = bot[base];
  if (topBar != '_') return midBar == '_' ? '4' : '1';
  if (midLeft == '|') {
    if (midBar == '_') {
      if (midRight == '|') return botLeft == '|' ? '8' : '9';
      return botLeft == '|' ? '6' : '5';
    }
    return '0';
  }
  if (midBar == '_') return botLeft == '|' ? '2' : '3';
  return '7';
}

int main() {
  std::string input;
  char chunk[1 << 16];
  std::size_t got = 0;
  while ((got = std::fread(chunk, 1, sizeof chunk, stdin)) > 0) input.append(chunk, got);
  std::string output;
  std::string rows[3];
  std::size_t position = 0;
  for (;;) {
    bool complete = true;
    for (int index = 0; index < 3; index++) {
      if (position >= input.size()) {
        complete = false;
        break;
      }
      std::size_t end = input.find('\n', position);
      if (end == std::string::npos) end = input.size();
      rows[index].assign(input, position, end - position);
      while (!rows[index].empty() && rows[index].back() == '\r') rows[index].pop_back();
      position = end < input.size() ? end + 1 : end;
    }
    if (!complete) break;
    std::size_t width = 0;
    for (const std::string& row : rows) width = std::max(width, row.size());
    const std::size_t digits = (width + 2) / 3;
    for (std::string& row : rows) row.resize(digits * 3, ' ');
    for (std::size_t index = 0; index < digits; index++) {
      output.push_back(recognize(rows[0], rows[1], rows[2], index * 3));
    }
    output.push_back('\n');
  }
  std::fwrite(output.data(), 1, output.size(), stdout);
  return 0;
}
