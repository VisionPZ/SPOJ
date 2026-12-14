#include <cstdio>
#include <vector>

struct Frame {
    int size;
    int maxHeight;
    int depth;
};

int main() {
    int testCount;
    if (std::scanf("%d", &testCount) != 1) {
        return 0;
    }
    std::vector<char> buffer(400005);
    std::vector<Frame> stack;
    stack.reserve(175005);
    for (int test = 0; test < testCount; ++test) {
        if (std::scanf("%400004s", buffer.data()) != 1) {
            return 0;
        }
        stack.clear();
        long long answer = 0;
        for (const char* position = buffer.data(); *position != '\0'; ++position) {
            if (*position == '(') {
                stack.push_back(Frame{0, 0, static_cast<int>(stack.size())});
            } else {
                Frame frame = stack.back();
                stack.pop_back();
                int size = frame.size + 1;
                int height = frame.maxHeight + 1;
                long long area = (2LL * size - 1) * height;
                if (frame.depth % 2 == 0) {
                    answer += area;
                } else {
                    answer -= area;
                }
                if (!stack.empty()) {
                    stack.back().size += size;
                    if (height > stack.back().maxHeight) {
                        stack.back().maxHeight = height;
                    }
                }
            }
        }
        std::printf("%lld\n", answer);
    }
    return 0;
}
