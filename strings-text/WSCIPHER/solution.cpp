#include <cstdio>
#include <cstring>

int main()
{

    for (;;)
    {
        int k1, k2, k3;

        if (scanf("%d %d %d", &k1, &k2, &k3) != 3)
            break;
        if (k1 == 0 && k2 == 0 && k3 == 0)
            break;

        char s[100];
        if (scanf("%s", s) != 1)
            break;
        int N = (int)strlen(s);
        char out[100];
        out[N] = 0;

        for (int pos = 0; pos < N; pos++)
        {
            char ch = s[pos];
            int groupKey;
            if (ch >= 'a' && ch <= 'i')
                groupKey = k1;
            else if (ch >= 'j' && ch <= 'r')
                groupKey = k2;
            else
                groupKey = k3;

            int step = groupKey % N;
            if (step == 0)
                step = groupKey;

            int nextPos = pos;
            int count = 0;
            while (count < groupKey)
            {
                nextPos = (nextPos + 1) % N;
                char nc = s[nextPos];
                int sameGroup = 0;
                if (ch >= 'a' && ch <= 'i')
                {
                    if (nc >= 'a' && nc <= 'i')
                        sameGroup = 1;
                }
                else if (ch >= 'j' && ch <= 'r')
                {
                    if (nc >= 'j' && nc <= 'r')
                        sameGroup = 1;
                }
                else
                {
                    if ((nc >= 's' && nc <= 'z') || nc == '_')
                        sameGroup = 1;
                }
                if (sameGroup)
                    count++;
            }
            out[nextPos] = ch;
        }

        printf("%s\n", out);
    }

    return 0;
}