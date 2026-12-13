#include <cstdio>

int main() {
    const char vowels[] = "aeiou";
    const char consonants[] = "bcdfghjklmnpqrstvwxyz";
    int vowelAt[26];
    int consonantAt[26];
    for (int i = 0; i < 26; ++i) {
        vowelAt[i] = -1;
        consonantAt[i] = -1;
    }
    for (int i = 0; vowels[i]; ++i) vowelAt[vowels[i] - 'a'] = i;
    for (int i = 0; consonants[i]; ++i) consonantAt[consonants[i] - 'a'] = i;
    static char text[50005];
    int cases;
    if (scanf("%d", &cases) != 1) return 0;
    while (cases-- > 0) {
        if (scanf("%50000s", text) != 1) return 0;
        int counts[26] = {};
        for (int i = 0; text[i]; ++i) {
            int c = text[i] - 'a';
            int k = ++counts[c];
            if (vowelAt[c] >= 0) {
                text[i] = consonants[((k - 1) * 5 + vowelAt[c]) % 21];
            } else {
                text[i] = vowels[((k - 1) * 21 + consonantAt[c]) % 5];
            }
        }
        printf("%s\n", text);
    }
    return 0;
}
