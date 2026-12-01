#include <stdio.h>
#include <string.h>

int main(void)
{
    char name[1000];

    /* fgets replaces gets(), which was removed from C11 because it cannot limit input length. */
    if (fgets(name, sizeof name, stdin) == NULL)
        name[0] = '\0';
    name[strcspn(name, "\n")] = '\0'; /* drop the trailing newline that fgets keeps */

    printf("Hello, World!\n");
    puts(name);
    return 0;
}
