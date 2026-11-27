/* client.c — clean QNX client (test fixture). */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/neutrino.h>

int main(void)
{
    int coid = name_open("good_server", 0);
    if (coid < 0) {
        perror("name_open");
        return EXIT_FAILURE;
    }
    struct {
        uint16_t type;
        char text[64];
    } msg;
    msg.type = 1;
    strcpy(msg.text, "hello");
    char reply[64];
    if (MsgSend(coid, &msg, sizeof(msg), reply, sizeof(reply)) < 0) {
        perror("MsgSend");
        return EXIT_FAILURE;
    }
    printf("server said: %s\n", reply);
    return EXIT_SUCCESS;
}
