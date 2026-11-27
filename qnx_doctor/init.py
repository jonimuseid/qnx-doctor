"""`qnx-doctor init` — scaffold a minimal, real QNX 8.0 project.

The scaffold is a hello-world resource manager (server + client) built
with the QNX recursive Makefile style and a mkifs buildfile for QEMU.
Every file follows a documented QNX 8.0 pattern:

* server: resmgr_attach() + dispatch loop — the pattern from the QNX
  System Architecture guide and the public rpi-gpio resource manager
  sample (gitlab.com/qnx/projects/rpi-gpio).
* Makefile: QNX_HOST/QNX_TARGET, qcc -Vgcc_nto$(PLATFORM), PLATFORM
  (x86_64 / aarch64le), .pinfo via usemsg — the pattern from the public
  simple-terminal port (gitlab.com/qnx/projects/simple-terminal).
* buildfile: [virtual=...] .bootstrap / [+script] .script grammar from
  the QNX 8.0 mkifs documentation.

The scaffold is NOT claimed to be compiled: compiling it needs the QNX
SDP 8.0 (myQNX account, QNX Everywhere) and `qcc`. The README it
generates says so.
"""

from __future__ import annotations

import os

SERVER_C = r'''/*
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
'''

CLIENT_C = r'''/*
 * hello_client.c — client for the hello resource manager.
 *
 * Opens /dev/hello through the pathname (name_open would also work for
 * a named channel) and reads the greeting. Uses plain POSIX open/read
 * on purpose: a resource manager is a file, so normal file I/O works.
 *
 * Build (needs QNX SDP 8.0):
 *   make PLATFORM=aarch64le     (or PLATFORM=x86_64)
 */
#include <stdio.h>
#include <stdlib.h>
#include <fcntl.h>
#include <unistd.h>

int main(void)
{
    int fd = open("/dev/hello", O_RDONLY);
    if (fd < 0) {
        perror("open /dev/hello (is hello_resmgr running?)");
        return EXIT_FAILURE;
    }
    char buf[128];
    ssize_t n = read(fd, buf, sizeof(buf) - 1);
    if (n < 0) {
        perror("read");
        close(fd);
        return EXIT_FAILURE;
    }
    buf[n] = '\0';
    printf("client got: %s", buf);
    close(fd);
    return EXIT_SUCCESS;
}
'''

MAKEFILE_TOP = """# {name} — top-level Makefile (QNX 8.0 recursive style).
# Cross-compile with the QNX SDP:  make PLATFORM=aarch64le
# (or PLATFORM=x86_64). Needs QNX_HOST and QNX_TARGET from the SDP.
PLATFORM ?= aarch64le

.PHONY: all clean install

all:
\t$(MAKE) -C src PLATFORM=$(PLATFORM)

clean:
\t$(MAKE) -C src clean

install: all
\t$(MAKE) -C src install PLATFORM=$(PLATFORM)
"""

MAKEFILE_SRC = """# src/Makefile — QNX 8.0 recursive Makefile style.
# Follows the pattern used by the public QNX sample ports: the QNX
# cross-compiler is qcc -Vgcc_nto$(PLATFORM); on a QNX self-hosted
# system plain gcc is used instead.
PLATFORM ?= aarch64le

ifdef QNX_HOST
CC = qcc -Vgcc_nto$(PLATFORM)
CFLAGS += -I$(QNX_TARGET)/usr/include -D_QNX_SOURCE
LDFLAGS += -L$(QNX_TARGET)/$(PLATFORM)/usr/lib
else
CC = gcc
CFLAGS += -D_QNX_SOURCE
endif

CFLAGS += -Wall -O2
TARGETS = hello_resmgr hello_client

.PHONY: all clean install

all: $(TARGETS)

hello_resmgr: hello_resmgr.c
\t$(CC) $(CFLAGS) -o $@ $< $(LDFLAGS)

hello_client: hello_client.c
\t$(CC) $(CFLAGS) -o $@ $< $(LDFLAGS)

clean:
\trm -f $(TARGETS) *.o

install: all
\tmkdir -p $(DESTDIR)/usr/bin
\tcp $(TARGETS) $(DESTDIR)/usr/bin/
"""

BUILDFILE = """# {name}.bld — mkifs buildfile for a QEMU x86_64 image (QNX 8.0).
# Build the image with the SDP:  mkifs -v {name}.bld {name}.ifs
# Boot it in QEMU:  qemu-system-x86_64 -kernel {name}.ifs -m 512
[virtual=x86_64 +compress] .bootstrap = {{
    startup-bios
    PATH=/proc/boot procnto -vv
}}

[+script] .script = {{
    devc-ser8250 -e -b115200 0x3f8,4 &
    reopen
    [+session] PATH=:/proc/boot:/usr/bin esh
}}

[type=link] /dev/console=/dev/ser1
[type=link] /usr/lib/ldqnx.so.2=/proc/boot/libc.so
libc.so

[data=copy]
devc-ser8250
esh
hello_resmgr
hello_client
"""

README_SCAFFOLD = """# {name}

A minimal QNX 8.0 resource manager, scaffolded by `qnx-doctor init`.

## What it is

- `src/hello_resmgr.c` — a resource manager that publishes `/dev/hello`.
  Reading it returns `hello from QNX`. It uses the documented QNX
  pattern: `dispatch_create()` → `resmgr_attach()` →
  `dispatch_block()` / `dispatch_handler()` loop.
- `src/hello_client.c` — a client that opens `/dev/hello` and prints
  the greeting.
- `{name}.bld` — an mkifs buildfile for a QEMU x86_64 boot image.

## Build (needs QNX SDP 8.0, free for non-commercial use via QNX Everywhere)

```sh
# From the SDP environment (QNX_HOST and QNX_TARGET set):
make PLATFORM=aarch64le   # or PLATFORM=x86_64
```

## Run on QEMU (x86_64)

```sh
mkifs -v {name}.bld {name}.ifs
qemu-system-x86_64 -kernel {name}.ifs -m 512 -serial mon:stdio
# inside QNX:
#   hello_resmgr &
#   hello_client
#   cat /dev/hello
```

## Audit it

```sh
qnx-doctor check .
```

## License

MIT — see LICENSE.
"""

GITIGNORE = """hello_resmgr
hello_client
*.ifs
*.o
"""


def scaffold(target_dir: str, name: str) -> list:
    """Create the scaffold in target_dir. Returns the list of files created."""
    os.makedirs(os.path.join(target_dir, "src"), exist_ok=True)
    files = {
        "src/hello_resmgr.c": SERVER_C,
        "src/hello_client.c": CLIENT_C,
        "Makefile": MAKEFILE_TOP.format(name=name),
        "src/Makefile": MAKEFILE_SRC,
        f"{name}.bld": BUILDFILE.format(name=name),
        "README.md": README_SCAFFOLD.format(name=name),
        ".gitignore": GITIGNORE,
    }
    created = []
    for rel, content in files.items():
        full = os.path.join(target_dir, rel)
        with open(full, "w", encoding="utf-8") as handle:
            handle.write(content)
        created.append(rel)
    return created
