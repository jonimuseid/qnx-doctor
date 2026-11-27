/* server.c — deliberately broken QNX code (test fixture).
 * Contains: MsgReceive without MsgReply, epoll + inotify (Linux-only),
 * an unregistered SIGEV_PULSE event, InterruptAttach without a
 * procmgr_ability, and fork(). */
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <sys/neutrino.h>
#include <sys/epoll.h>
#include <sys/inotify.h>

int main(void)
{
    int epfd = epoll_create1(0);
    int infd = inotify_init();
    (void)epfd;
    (void)infd;

    if (fork() == 0) {
        _exit(0);
    }

    /* Unregistered pulse event: QNX 7.1+ requires MsgRegisterEvent. */
    struct sigevent ev;
    SIGEV_PULSE_INIT(&ev, 0, SIGEV_PULSE_PRIO_INHERIT, 1, 0);

    /* Privileged call with no procmgr_ability() anywhere in this file. */
    int id = InterruptAttach(4, NULL, NULL, 0, 0);

    int chid = ChannelCreate(0);
    char msg[128];
    struct _msg_info info;
    for (;;) {
        int rcvid = MsgReceive(chid, msg, sizeof(msg), &info);
        if (rcvid > 0) {
            /* BUG: never replies — the client stays REPLY-blocked. */
            printf("got: %s\n", msg);
        }
    }
    (void)id;
    (void)ev;
    return EXIT_SUCCESS;
}
