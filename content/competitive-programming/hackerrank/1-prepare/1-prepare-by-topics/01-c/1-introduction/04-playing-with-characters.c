#include <stdio.h>
#include <string.h>

/* Read one line with fgets (gets() was removed from C11) and drop the trailing newline. */
static void read_line(char *buf, int size)
{
    if (fgets(buf, size, stdin) == NULL)
        buf[0] = '\0';
    buf[strcspn(buf, "\n")] = '\0';
}

int main(void)
{
    char ch;
    char stri[100], sent[10000];

    scanf("%c\n", &ch);
    read_line(stri, sizeof stri);
    read_line(sent, sizeof sent);

    printf("%c\n", ch);
    puts(stri);
    puts(sent);

    return 0;
}
