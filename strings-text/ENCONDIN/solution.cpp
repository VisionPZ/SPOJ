#include <cstdio>
#include <string>

namespace {

void appendEncoded(const std::string& line, std::string& out) {
  std::size_t literalStart = 0;
  bool inLiteral = false;
  std::size_t index = 0;
  const std::size_t size = line.size();
  auto flushLiteral = [&]() {
    if (!inLiteral) return;
    out.push_back('1');
    for (std::size_t position = literalStart; position < index; ++position) {
      if (line[position] == '1') out.push_back('1');
      out.push_back(line[position]);
    }
    out.push_back('1');
    inLiteral = false;
  };
  while (index < size) {
    std::size_t end = index;
    while (end < size && line[end] == line[index]) ++end;
    std::size_t count = end - index;
    const char value = line[index];
    if (count == 1) {
      if (!inLiteral) {
        inLiteral = true;
        literalStart = index;
      }
    } else {
      flushLiteral();
      while (count > 9) {
        out.push_back('9');
        out.push_back(value);
        count -= 9;
      }
      if (count >= 2) {
        out.push_back(static_cast<char>('0' + static_cast<int>(count)));
        out.push_back(value);
      } else {
        inLiteral = true;
        literalStart = end - 1;
      }
    }
    index = end;
  }
  flushLiteral();
}

}

int main() {
  std::string line;
  std::string out;
  line.reserve(1 << 16);
  out.reserve(1 << 16);
  char buffer[1 << 16];
  std::size_t length = 0;
  std::size_t position = 0;
  while (true) {
    if (position == length) {
      length = std::fread(buffer, 1, sizeof(buffer), stdin);
      position = 0;
      if (length == 0) break;
    }
    const char value = buffer[position++];
    if (value == '\n') {
      appendEncoded(line, out);
      out.push_back('\n');
      line.clear();
      if (out.size() >= (1u << 16)) {
        const std::size_t written = std::fwrite(out.data(), 1, out.size(), stdout);
        if (written != out.size()) return 0;
        out.clear();
      }
    } else {
      line.push_back(value);
    }
  }
  if (!line.empty()) appendEncoded(line, out);
  if (!out.empty()) {
    const std::size_t written = std::fwrite(out.data(), 1, out.size(), stdout);
    if (written != out.size()) return 0;
  }
  return 0;
}
