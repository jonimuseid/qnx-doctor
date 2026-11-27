# Codelab: port a Linux C project to QNX 8.0 with qnx-doctor

**Time:** ~30 minutes. **Needs:** Python 3.9+, a terminal, no QNX
license — everything in this codelab runs on the host. (Compiling for
the target and booting the image need the free QNX SDP 8.0; that step
is marked clearly at the end.)

## 1. Install qnx-doctor

```sh
pip install qnx-doctor
qnx-doctor version   # 1.0.0
```

## 2. Take a Linux project and audit it

Use the deliberately broken fixture shipped in this repo (or your own
project — the steps are the same):

```sh
git clone https://github.com/jonimuseid/qnx-doctor.git
cd qnx-doctor
qnx-doctor check tests/fixtures/bad-qnx
```

You get a FAIL with 5 errors, 12 warnings and 1 info. Read them top
to bottom; each finding names a rule, a file:line, and the fix.

## 3. Fix the Linux-only APIs (API001)

The server uses `epoll_create1()` and `inotify_init()` — neither
exists on QNX Neutrino. qnx-doctor prints the alternative next to
each finding:

```c
/* before */
int epfd = epoll_create1(0);
int infd = inotify_init();

/* after */
int ionfd = ionotify("/dev/sensor", _NOTIFY_COND_INPUT, 0, NULL, NULL);
```

`ionotify()` is QNX's answer to both: it watches files, devices and
pulses with one call. For plain sockets, `select()` / `poll()` work
unchanged.

## 4. Fix the message-passing bug (API003)

```c
/* before — the client waits forever */
int rcvid = MsgReceive(chid, msg, sizeof(msg), &info);
printf("got: %s\n", msg);

/* after — every receive gets a reply */
int rcvid = MsgReceive(chid, msg, sizeof(msg), &info);
if (rcvid > 0) {
    MsgReply(rcvid, EOK, "ack", 4);
}
```

On QNX, a client that sent a message is REPLY-blocked until the
server replies. A server that receives and never replies is a
deadlock, not a bug you can work around. (If you use the dispatch
library — `dispatch_block()` / `dispatch_handler()` — the library
replies for you; qnx-doctor knows that and doesn't flag it.)

## 5. Register the event (API004) and grant the ability (API005)

Since QNX 7.1, events are secure by default: an event must be
registered before it can be delivered.

```c
struct sigevent ev;
SIGEV_PULSE_INIT(&ev, 0, SIGEV_PULSE_PRIO_INHERIT, 1, 0);
MsgRegisterEvent(&ev, 0);   /* <-- add this */
```

And a privileged call needs its ability granted up front:

```c
/* before: InterruptAttach() fails at runtime */
int id = InterruptAttach(4, handler, NULL, 0, 0);

/* after: grant the ability first */
procmgr_ability(0, PROCMGR_ADN_NONROOT | PROCMGR_AOP_ALLOW |
                   PROCMGR_AID_INTERRUPT | PROCMGR_AID_EOL);
int id = InterruptAttach(4, handler, NULL, 0, 0);
```

## 6. Fix the build (PRJ001, PRJ002, PRJ004)

A QNX Makefile cross-compiles with `qcc`, not `gcc`, and declares
its target:

```make
# before
CC = gcc

# after
PLATFORM ?= aarch64le
ifdef QNX_HOST
CC = qcc -Vgcc_nto$(PLATFORM)
CFLAGS += -I$(QNX_TARGET)/usr/include -D_QNX_SOURCE
else
CC = gcc
endif
```

The `ifdef QNX_HOST` keeps the project buildable on a plain Linux
host (for the audit) and on a QNX self-hosted system.

## 7. Fix the buildfile (BLD001–BLD011)

The fixture's `broken.bld` has no `.bootstrap` section, a backslash
continuation, two attribute groups on one line, and an unbalanced
brace. A valid minimal buildfile looks like this (see
`tests/fixtures/good-qnx/good.bld`):

```
[virtual=x86_64 +compress] .bootstrap = {
    startup-bios
    PATH=/proc/boot procnto -vv
}

[+script] .script = {
    devc-ser8250 -e -b115200 0x3f8,4 &
    reopen
    [+session] PATH=:/proc/boot esh
}

[type=link] /dev/console=/dev/ser1
[type=link] /usr/lib/ldqnx.so.2=/proc/boot/libc.so
libc.so

[data=copy]
devc-ser8250
esh
server
```

Rules of thumb qnx-doctor enforces: one `[...]` group per line,
no `\` continuations, a space before every `#` comment, and a
`.bootstrap` that contains both a `startup-*` program and `procnto`.

## 8. Re-audit — and compare with the clean fixture

```sh
qnx-doctor check tests/fixtures/good-qnx
# result: OK  (0 errors, 0 warnings, 0 info)
```

The good fixture is the same project after all seven fixes. Diff
the two fixtures to see exactly what changed.

## 9. Scaffold your own project

```sh
qnx-doctor init my-sensor --name my-sensor
qnx-doctor check my-sensor   # OK — the scaffold audits clean
```

You get a resource manager (`/dev/hello`), a client, a recursive
Makefile and a QEMU buildfile. Replace the hello logic with your
own — the audit stays green as long as the patterns stay QNX-clean.

## 10. Build and boot (needs the free QNX SDP 8.0)

1. Create a myQNX account at https://qnx.software (QNX Everywhere,
   free for non-commercial use) and download SDP 8.0.
2. Source the SDP environment (`QNX_HOST` / `QNX_TARGET`), then:
   ```sh
   make PLATFORM=aarch64le
   mkifs -v my-sensor.bld my-sensor.ifs
   qemu-system-x86_64 -kernel my-sensor.ifs -m 512 -serial mon:stdio
   ```
3. Inside QNX: run the resource manager, then the client, then
   `cat /dev/hello`.

## What you learned

* QNX is message-passing first: `ChannelCreate` / `MsgSend` /
  `MsgReceive` / `MsgReply`, with `name_attach` / `name_open` for
  discovery — not sockets, not epoll.
* Privilege is explicit: `procmgr_ability()` before the privileged
  call, and events must be registered (`MsgRegisterEvent`) since
  QNX 7.1.
* The image is built from a buildfile, and `mkifs` silently ignores
  typos — so the buildfile deserves a linter of its own.
* All of this can be checked on the host, before the SDP is
  installed. That is the whole point of qnx-doctor.
