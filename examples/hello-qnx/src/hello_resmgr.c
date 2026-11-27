/*
 * hello_resmgr.c — a minimal QNX 8.0 resource manager.
 *
 * Publishes /dev/hello. Reading it returns "hello from QNX\n".
 * Written against the QNX 8.0 documented resource-manager pattern:
 * dispatch_create() -> resmgr_attach() -> dispatch_block() /
 * dispatch_handler() loop, with iofunc_* helpers.
 *
 * Build (needs QNX SDP 8.0):
 *   make PLATFORM=aarch64le     (or PLATFORM=x86_64)
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <errno.h>
#include <unistd.h>
#include <sys/neutrino.h>
#include <sys/iofunc.h>
#include <sys/dispatch.h>
#include <sys/procmgr.h>

#define HELLO_MSG "hello from QNX\n"

static resmgr_connect_funcs_t connect_funcs;
static resmgr_io_funcs_t io_funcs;
static iofunc_attr_t attr;

static int hello_read(resmgr_context_t *ctp, io_read_t *msg,
                      iofunc_ocb_t *ocb)
{
    int rc = iofunc_read_verify(ctp, msg, ocb, NULL);
    if (rc != EOK)
        return rc;
    if (ocb->offset != 0)
        return EOK;
    size_t len = strlen(HELLO_MSG);
    if (msg->i.nbytes < len)
        len = msg->i.nbytes;
    /* The reply data goes straight into the message buffer, exactly as
     * the QNX rpi-gpio resource manager sample does in read_gpio(). */
    memcpy((char *)msg, HELLO_MSG, len);
    _IO_SET_READ_NBYTES(ctp, len);
    ocb->offset = len;
    return _RESMGR_PTR(ctp, msg, len);
}

int main(int argc, char **argv)
{
    (void)argc;
    (void)argv;

    /* Needs the priority ability only if we raise our priority later;
     * kept here as the documented pattern for a privileged manager. */
    if (procmgr_ability(0, PROCMGR_ADN_NONROOT | PROCMGR_AOP_ALLOW |
                               PROCMGR_AID_PRIORITY | PROCMGR_AID_EOL) != EOK) {
        perror("procmgr_ability");
        /* Not fatal for the hello manager; continue without it. */
    }

    dispatch_t *dpp = dispatch_create();
    if (dpp == NULL) {
        perror("dispatch_create");
        return EXIT_FAILURE;
    }

    iofunc_func_init(_RESMGR_CONNECT_NFUNCS, &connect_funcs,
                     _RESMGR_IO_NFUNCS, &io_funcs);
    io_funcs.read = hello_read;
    iofunc_attr_init(&attr, S_IFREG | 0444, 0, 0);

    int id = resmgr_attach(dpp, NULL, "/dev/hello", _FTYPE_ANY,
                           _RESMGR_FLAG_DIR, &connect_funcs, &io_funcs,
                           &attr);
    if (id < 0) {
        perror("resmgr_attach");
        return EXIT_FAILURE;
    }

    dispatch_context_t *ctp = dispatch_context_alloc(dpp);
    if (ctp == NULL) {
        perror("dispatch_context_alloc");
        return EXIT_FAILURE;
    }

    printf("hello_resmgr: serving /dev/hello (pid %d)\n", getpid());
    for (;;) {
        ctp = dispatch_block(ctp);
        if (ctp == NULL) {
            perror("dispatch_block");
            return EXIT_FAILURE;
        }
        dispatch_handler(ctp);
    }
    return EXIT_SUCCESS;
}
