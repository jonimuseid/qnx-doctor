/* server.c — clean QNX message-passing server (test fixture).
 * Pattern from the QNX 8.0 System Architecture guide: ChannelCreate,
 * name_attach, MsgReceive / MsgReply loop, procmgr_ability for the
 * priority ability used by SchedSet. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/neutrino.h>
#include <sys/procmgr.h>

int main(void)
{
    if (procmgr_ability(0, PROCMGR_ADN_NONROOT | PROCMGR_AOP_ALLOW |
                               PROCMGR_AID_PRIORITY |
                               PROCMGR_AID_PUBLIC_CHANNEL |
                               PROCMGR_AID_EOL) != EOK) {
        perror("procmgr_ability");
        return EXIT_FAILURE;
    }

    int chid = ChannelCreate(0);
    if (chid < 0) {
        perror("ChannelCreate");
        return EXIT_FAILURE;
    }
    if (name_attach(NULL, "good_server", 0) == NULL) {
        perror("name_attach");
        return EXIT_FAILURE;
    }

    struct {
        uint16_t type;
        char text[64];
    } msg;
    struct _msg_info info;
    for (;;) {
        int rcvid = MsgReceive(chid, &msg, sizeof(msg), &info);
        if (rcvid < 0) {
            perror("MsgReceive");
            continue;
        }
        if (rcvid == 0) {
            /* A pulse: nothing to reply to. */
            continue;
        }
        char reply[64];
        snprintf(reply, sizeof(reply), "ack: %s", msg.text);
        MsgReply(rcvid, EOK, reply, strlen(reply) + 1);
    }
    return EXIT_SUCCESS;
}
