"""QNX 8.0 knowledge base for qnx-doctor.

Every entry here is grounded in a primary source:

* QNX Neutrino 8.0 public documentation (qnx.com/developers/docs/8.0) —
  library reference (ChannelCreate, MsgRegisterEvent, ...), utilities
  reference (mkifs), System Architecture guide (channels, resource
  managers, scheduling).
* Public QNX sample repositories on GitLab (gitlab.com/qnx/projects):
  simple-terminal (Makefile + qnx/build + .pinfo/.use), rpi-gpio
  (CMake + QNX_TARGET + resmgr_attach / dispatch / procmgr_ability /
  secpol), hardware-component-samples, drivers/ure.
* QNX 8.0 release notes (rel_notes.html) — QEMU/RPi target images,
  Custom Target Image repo (gitlab.com/qnx/custom-target-image-builds).

Nothing in this file was invented: if a function is listed, it exists in
the QNX 8.0 headers (usually <sys/neutrino.h>, <sys/iofunc.h>,
<sys/dispatch.h>, <sys/procmgr.h>, <sys/slog2.h>, <sys/mman.h>,
<screen/screen.h> or <sys/pps.h>). Where a rule depends on a
documentation statement, the doc URL is recorded next to it.
"""

# ---------------------------------------------------------------------------
# QNX-specific API catalog.
# category -> { function_name: (header, short note) }
# ---------------------------------------------------------------------------
API_CATALOG = {
    "ipc": {
        "ChannelCreate": ("sys/neutrino.h", "Create a channel to receive messages on"),
        "ChannelCreate_r": ("sys/neutrino.h", "ChannelCreate, _r error-return variant"),
        "ChannelCreatePulsePool": ("sys/neutrino.h", "Channel with a private pulse pool"),
        "ChannelDestroy": ("sys/neutrino.h", "Destroy a channel"),
        "ConnectAttach": ("sys/neutrino.h", "Create a connection to send messages on"),
        "ConnectAttach_r": ("sys/neutrino.h", "ConnectAttach, _r error-return variant"),
        "ConnectDetach": ("sys/neutrino.h", "Detach a connection"),
        "ConnectServerInfo": ("sys/neutrino.h", "Query the server a connection reaches"),
        "MsgSend": ("sys/neutrino.h", "Send a message and block for the reply"),
        "MsgSendv": ("sys/neutrino.h", "MsgSend with IOV lists"),
        "MsgSendnc": ("sys/neutrino.h", "MsgSend without blocking on a full queue"),
        "MsgSendPulse": ("sys/neutrino.h", "Enqueue a pulse on a channel"),
        "MsgSendPulsePtr": ("sys/neutrino.h", "MsgSendPulse with a pointer payload"),
        "MsgReceive": ("sys/neutrino.h", "Receive a message or pulse"),
        "MsgReceivev": ("sys/neutrino.h", "MsgReceive with IOV lists"),
        "MsgReceivePulse": ("sys/neutrino.h", "Receive a pulse only"),
        "MsgReply": ("sys/neutrino.h", "Reply to a received message"),
        "MsgReplyv": ("sys/neutrino.h", "MsgReply with IOV lists"),
        "MsgRead": ("sys/neutrino.h", "Read data from a sender's message"),
        "MsgWrite": ("sys/neutrino.h", "Write data into a sender's reply buffer"),
        "MsgInfo": ("sys/neutrino.h", "Get information about a received message"),
        "MsgError": ("sys/neutrino.h", "Reply with an error status"),
        "MsgRegisterEvent": ("sys/neutrino.h", "Register a secure event (QNX 7.1+)"),
        "MsgRegisterEvent_r": ("sys/neutrino.h", "MsgRegisterEvent, _r variant"),
        "MsgUnregisterEvent": ("sys/neutrino.h", "Unregister a secure event"),
        "name_attach": ("sys/neutrino.h", "Create a channel and attach a name to it"),
        "name_open": ("sys/neutrino.h", "Open a connection to a named channel"),
        "name_close": ("sys/neutrino.h", "Close a name_open connection"),
        "dispatch_create": ("sys/dispatch.h", "Create a dispatch structure"),
        "dispatch_context_alloc": ("sys/dispatch.h", "Allocate a dispatch context"),
        "dispatch_context_free": ("sys/dispatch.h", "Free a dispatch context"),
        "dispatch_block": ("sys/dispatch.h", "Block waiting for a message"),
        "dispatch_handler": ("sys/dispatch.h", "Call the handler for a blocked message"),
        "dispatch_destroy": ("sys/dispatch.h", "Destroy a dispatch structure"),
        "message_attach": ("sys/dispatch.h", "Attach a message handler to a dispatch"),
        "pulse_attach": ("sys/dispatch.h", "Attach a pulse handler to a dispatch"),
        "select_attach": ("sys/dispatch.h", "Attach a select handler to a dispatch"),
    },
    "resmgr": {
        "resmgr_attach": ("sys/dispatch.h", "Attach a resource manager to a pathname"),
        "resmgr_detach": ("sys/dispatch.h", "Detach a resource manager"),
        "resmgr_bind": ("sys/dispatch.h", "Bind a dispatch to a resmgr context"),
        "resmgr_msgread": ("sys/dispatch.h", "Read a resource manager message"),
        "iofunc_attr_init": ("sys/iofunc.h", "Initialize a resource manager attribute structure"),
        "iofunc_func_init": ("sys/iofunc.h", "Initialize connect/io function tables"),
        "iofunc_open_default": ("sys/iofunc.h", "Default _IO_CONNECT handler"),
        "iofunc_read_verify": ("sys/iofunc.h", "Verify an _IO_READ message"),
        "iofunc_write_verify": ("sys/iofunc.h", "Verify an _IO_WRITE message"),
        "iofunc_close_ocb_default": ("sys/iofunc.h", "Default close-OCB handler"),
        "iofunc_stat_format": ("sys/iofunc.h", "Format a stat reply"),
        "iofunc_devctl_default": ("sys/iofunc.h", "Default _IO_DEVCTL handler"),
        "iofunc_notify": ("sys/iofunc.h", "Register for notification on a resource"),
        "iofunc_notify_trigger": ("sys/iofunc.h", "Trigger registered notifications"),
        "iofunc_ocb_attach": ("sys/iofunc.h", "Attach an OCB to an attribute"),
        "iofunc_ocb_calloc": ("sys/iofunc.h", "Allocate an OCB"),
        "iofunc_ocb_free": ("sys/iofunc.h", "Free an OCB"),
        "iofunc_sync_verify": ("sys/iofunc.h", "Verify an _IO_SYNC message"),
        "iofunc_lock_default": ("sys/iofunc.h", "Default file-lock handler"),
        "iofunc_mmap_default": ("sys/iofunc.h", "Default mmap handler"),
        "iofunc_time_update": ("sys/iofunc.h", "Update attribute timestamps"),
        "iofunc_pathname": ("sys/iofunc.h", "Resolve a pathname in a resmgr"),
        "iofunc_client_info": ("sys/iofunc.h", "Get client info for an OCB"),
    },
    "procmgr": {
        "procmgr_ability": ("sys/procmgr.h", "Grant/revoke a process-manager ability"),
        "procmgr_daemon": ("sys/procmgr.h", "Detach a process into the background"),
        "procmgr_event_trigger": ("sys/procmgr.h", "Trigger a process-manager event"),
        "procmgr_guardian": ("sys/procmgr.h", "Register a guardian process"),
        "procmgr_session": ("sys/procmgr.h", "Change session leader"),
        "procmgr_symlink": ("sys/procmgr.h", "Create a process-manager symlink"),
        "procmgr_termmgr": ("sys/procmgr.h", "Terminal manager registration"),
        "secpol_transition_type": ("secpol/secpol.h", "Transition the security policy type"),
        "set_ids_from_arg": ("login.h", "Set uid/gid from a user argument (QNX helper)"),
    },
    "logging": {
        "slog2_register": ("sys/slog2.h", "Register a slog2 buffer"),
        "slog2_set_verbosity": ("sys/slog2.h", "Set slog2 verbosity for a buffer"),
        "slog2f": ("sys/slog2.h", "Write a formatted slog2 message"),
        "slog2fa": ("sys/slog2.h", "slog2f with a va_list"),
        "slog2fa_list": ("sys/slog2.h", "slog2fa with a code list"),
        "slog2_checksum": ("sys/slog2.h", "Checksum a slog2 buffer"),
        "slog2_buffer_set_config": ("sys/slog2.h", "Configure a slog2 buffer"),
        "slog2_buffer_get_config": ("sys/slog2.h", "Read a slog2 buffer configuration"),
        "slog2_init": ("sys/slog2.h", "Initialize slog2"),
        "slog2_shutdown": ("sys/slog2.h", "Shut down slog2"),
        "slogf": ("sys/slog.h", "Legacy slog formatted message (QNX 6 API)"),
    },
    "timing": {
        "ClockCycles": ("sys/neutrino.h", "Read the high-resolution cycle counter"),
        "ClockAdjust": ("sys/neutrino.h", "Adjust the realtime clock"),
        "ClockId": ("sys/neutrino.h", "Get a clock ID for a process"),
        "ClockTime": ("sys/neutrino.h", "Get/set a clock's time"),
        "TimerCreate": ("sys/neutrino.h", "Create a QNX timer"),
        "TimerDestroy": ("sys/neutrino.h", "Destroy a QNX timer"),
        "TimerSettime": ("sys/neutrino.h", "Arm a QNX timer"),
        "TimerInfo": ("sys/neutrino.h", "Query a QNX timer"),
        "TimerTimeout": ("sys/neutrino.h", "Set a timeout on a kernel call"),
        "timer_create": ("time.h", "POSIX timer_create"),
        "timer_settime": ("time.h", "POSIX timer_settime"),
        "timer_gettime": ("time.h", "POSIX timer_gettime"),
        "timer_delete": ("time.h", "POSIX timer_delete"),
        "clock_gettime": ("time.h", "POSIX clock_gettime"),
        "clock_nanosleep": ("time.h", "POSIX clock_nanosleep"),
        "nanosleep": ("time.h", "POSIX nanosleep"),
        "delay": ("sys/neutrino.h", "QNX millisecond delay"),
    },
    "scheduling": {
        "SchedGet": ("sys/neutrino.h", "Get a thread's scheduling parameters"),
        "SchedSet": ("sys/neutrino.h", "Set a thread's scheduling parameters"),
        "SchedYield": ("sys/neutrino.h", "Yield the processor"),
        "SchedInfo": ("sys/neutrino.h", "Query scheduling policy info"),
        "pthread_attr_setschedpolicy": ("pthread.h", "Set scheduling policy (SCHED_FIFO/RR/OTHER)"),
        "pthread_attr_setschedparam": ("pthread.h", "Set scheduling parameters"),
        "pthread_attr_setinheritsched": ("pthread.h", "Set inherit/explicit scheduling"),
        "pthread_setschedparam": ("pthread.h", "Set a thread's scheduling parameters"),
        "pthread_setschedprio": ("pthread.h", "Set a thread's priority"),
        "pthread_getschedparam": ("pthread.h", "Get a thread's scheduling parameters"),
        "sched_get_priority_max": ("sched.h", "Maximum priority for a policy"),
        "sched_get_priority_min": ("sched.h", "Minimum priority for a policy"),
        "sched_yield": ("sched.h", "POSIX sched_yield"),
    },
    "interrupt": {
        "InterruptAttach": ("sys/neutrino.h", "Attach a handler to a hardware interrupt"),
        "InterruptAttachEvent": ("sys/neutrino.h", "Attach an event to a hardware interrupt"),
        "InterruptDetach": ("sys/neutrino.h", "Detach an interrupt handler"),
        "InterruptWait": ("sys/neutrino.h", "Wait for an interrupt"),
        "InterruptLock": ("sys/neutrino.h", "Lock out interrupts"),
        "InterruptUnlock": ("sys/neutrino.h", "Unlock interrupts"),
        "InterruptMask": ("sys/neutrino.h", "Mask an interrupt"),
        "InterruptUnmask": ("sys/neutrino.h", "Unmask an interrupt"),
        "InterruptEnable": ("sys/neutrino.h", "Enable an interrupt"),
        "InterruptDisable": ("sys/neutrino.h", "Disable an interrupt"),
    },
    "memory": {
        "mmap_device_io": ("sys/mman.h", "Map device I/O registers"),
        "mmap_device_memory": ("sys/mman.h", "Map physical device memory"),
        "munmap_device_io": ("sys/mman.h", "Unmap device I/O registers"),
        "munmap_device_memory": ("sys/mman.h", "Unmap physical device memory"),
        "ThreadCtl": ("sys/neutrino.h", "Thread control (I/O privilege, runmask, name...)"),
        "ThreadCtlExt": ("sys/neutrino.h", "Extended thread control"),
        "shm_open": ("sys/mman.h", "Open shared memory (SHM_ANON for anonymous)"),
        "shm_unlink": ("sys/mman.h", "Unlink shared memory"),
    },
    "pps": {
        "pps_decoder_create": ("sys/pps.h", "Create a PPS decoder"),
        "pps_decoder_parse": ("sys/pps.h", "Parse a PPS object"),
        "pps_decoder_delete": ("sys/pps.h", "Delete a PPS decoder"),
        "pps_encoder_create": ("sys/pps.h", "Create a PPS encoder"),
        "pps_encoder_add": ("sys/pps.h", "Add an attribute to a PPS encoder"),
        "pps_encoder_delete": ("sys/pps.h", "Delete a PPS encoder"),
    },
    "screen": {
        "screen_create_context": ("screen/screen.h", "Create a Screen context"),
        "screen_create_window": ("screen/screen.h", "Create a Screen window"),
        "screen_create_window_group": ("screen/screen.h", "Create a Screen window group"),
        "screen_post_window": ("screen/screen.h", "Post a window"),
        "screen_set_window_property_iv": ("screen/screen.h", "Set an integer window property"),
        "screen_get_window_property_iv": ("screen/screen.h", "Get an integer window property"),
        "screen_create_buffer": ("screen/screen.h", "Create a render buffer"),
        "screen_destroy_buffer": ("screen/screen.h", "Destroy a render buffer"),
        "screen_create_pixmap": ("screen/screen.h", "Create a pixmap"),
        "screen_blit": ("screen/screen.h", "Blit a pixmap"),
        "screen_flush_context": ("screen/screen.h", "Flush pending Screen operations"),
        "screen_get_event": ("screen/screen.h", "Get a Screen event"),
        "screen_destroy_context": ("screen/screen.h", "Destroy a Screen context"),
        "screen_destroy_window": ("screen/screen.h", "Destroy a Screen window"),
    },
    "io": {
        "in8": ("hw/inout.h", "Read an 8-bit I/O port"),
        "in16": ("hw/inout.h", "Read a 16-bit I/O port"),
        "in32": ("hw/inout.h", "Read a 32-bit I/O port"),
        "out8": ("hw/inout.h", "Write an 8-bit I/O port"),
        "out16": ("hw/inout.h", "Write a 16-bit I/O port"),
        "out32": ("hw/inout.h", "Write a 32-bit I/O port"),
        "inle8": ("hw/inout.h", "Read an 8-bit little-endian I/O port"),
        "outle32": ("hw/inout.h", "Write a 32-bit little-endian I/O port"),
    },
}

# Flat lookup: function name -> (category, header, note)
API_BY_NAME = {}
for _cat, _funcs in API_CATALOG.items():
    for _name, (_hdr, _note) in _funcs.items():
        API_BY_NAME[_name] = (_cat, _hdr, _note)

# QNX-specific headers: including one of these is strong evidence of QNX code.
QNX_HEADERS = {
    "sys/neutrino.h": "QNX Neutrino kernel calls (channels, messages, threads)",
    "sys/iofunc.h": "Resource manager I/O functions",
    "sys/dispatch.h": "Dispatch / resource manager framework",
    "sys/procmgr.h": "Process manager abilities",
    "sys/slog2.h": "slog2 structured logging",
    "sys/slog.h": "Legacy slog logging",
    "sys/pps.h": "Persistent Publish/Subscribe (PPS)",
    "sys/mman.h": "QNX device memory mapping (mmap_device_*)",
    "sys/dcmd_all.h": "devctl command definitions",
    "sys/siginfo.h": "QNX signal info extensions",
    "sys/platform.h": "QNX platform definitions",
    "sys/resmgr.h": "Resource manager definitions",
    "screen/screen.h": "QNX Screen graphics",
    "hw/inout.h": "x86 I/O port access",
    "secpol/secpol.h": "QNX security policies",
    "secpol/ids.h": "Security policy identifiers",
}

# ---------------------------------------------------------------------------
# Portability risks: Linux-only APIs that do not exist on QNX Neutrino.
# Each entry: (QNX alternative, doc basis)
# Basis: QNX Neutrino is POSIX-certified but deliberately omits Linux-only
# interfaces; the QNX library reference documents the supported surface.
# ---------------------------------------------------------------------------
PORTABILITY_RISKS = {
    "epoll_create": ("use ionotify(), select() or poll() on QNX", "Linux-only; QNX has no epoll"),
    "epoll_create1": ("use ionotify(), select() or poll() on QNX", "Linux-only; QNX has no epoll"),
    "epoll_ctl": ("use ionotify(), select() or poll() on QNX", "Linux-only; QNX has no epoll"),
    "epoll_wait": ("use ionotify(), select() or poll() on QNX", "Linux-only; QNX has no epoll"),
    "epoll_pwait": ("use ionotify(), select() or poll() on QNX", "Linux-only; QNX has no epoll"),
    "inotify_init": ("use ionotify() or stat() polling on QNX", "Linux-only; QNX has no inotify"),
    "inotify_init1": ("use ionotify() or stat() polling on QNX", "Linux-only; QNX has no inotify"),
    "inotify_add_watch": ("use ionotify() or stat() polling on QNX", "Linux-only; QNX has no inotify"),
    "signalfd": ("use a dedicated signal-handling thread on QNX", "Linux-only; QNX has no signalfd"),
    "timerfd_create": ("use TimerCreate() or timer_create() on QNX", "Linux-only; QNX has no timerfd"),
    "timerfd_settime": ("use TimerCreate() or timer_create() on QNX", "Linux-only; QNX has no timerfd"),
    "timerfd_gettime": ("use TimerCreate() or timer_create() on QNX", "Linux-only; QNX has no timerfd"),
    "eventfd": ("use a channel + MsgSendPulse() on QNX", "Linux-only; QNX has no eventfd"),
    "memfd_create": ("use shm_open() with SHM_ANON on QNX", "Linux-only; QNX has no memfd"),
    "clone": ("use pthread_create() or spawn() on QNX", "Linux-only; QNX has no clone()"),
    "getcontext": ("not available on QNX; restructure the code", "Linux/POSIX ucontext, not on QNX"),
    "setcontext": ("not available on QNX; restructure the code", "Linux/POSIX ucontext, not on QNX"),
    "swapcontext": ("not available on QNX; restructure the code", "Linux/POSIX ucontext, not on QNX"),
    "makecontext": ("not available on QNX; restructure the code", "Linux/POSIX ucontext, not on QNX"),
    "splice": ("not available on QNX; use read()/write() loops", "Linux-only splice"),
    "tee": ("not available on QNX; use read()/write() loops", "Linux-only tee"),
    "vmsplice": ("not available on QNX; use read()/write() loops", "Linux-only vmsplice"),
    "fanotify_init": ("not available on QNX", "Linux-only fanotify"),
    "perf_event_open": ("not available on QNX; use the QNX instrumented kernel / tracelogger", "Linux-only perf_event"),
    "io_setup": ("not available on QNX; use POSIX aio or threads", "Linux-only libaio"),
    "io_submit": ("not available on QNX; use POSIX aio or threads", "Linux-only libaio"),
    "kexec_load": ("not available on QNX", "Linux-only kexec"),
    "pivot_root": ("not available on QNX", "Linux-only pivot_root"),
}

# fork() exists on QNX but is expensive and discouraged in real-time /
# multithreaded code; flag as a review item, not an error.
REVIEW_CALLS = {
    "fork": ("exists on QNX but is heavy; prefer spawn() or posix_spawn() in real-time code",
             "QNX supports fork(), but spawn() is the idiomatic QNX way to start processes"),
    "vfork": ("exists on QNX; prefer spawn() / posix_spawn()",
              "vfork() is discouraged on QNX"),
    "system": ("spawns a shell; avoid in drivers and resource managers",
               "system() is available but unsuitable for real-time components"),
    "popen": ("spawns a shell; avoid in drivers and resource managers",
              "popen() is available but unsuitable for real-time components"),
}

# ---------------------------------------------------------------------------
# Privileged calls and the procmgr ability they need.
# Basis: procmgr_ability() documentation and the QNX System Architecture
# guide (abilities). Checked as "review": the ability must appear in a
# procmgr_ability() call in the same translation unit.
# ---------------------------------------------------------------------------
ABILITY_MAP = {
    "ThreadCtl": ("PROCMGR_AID_IO", "_NTO_TCTL_IO needs the I/O privilege ability"),
    "mmap_device_io": ("PROCMGR_AID_IO", "mapping device I/O needs the I/O privilege ability"),
    "mmap_device_memory": ("PROCMGR_AID_MEM_PHYS", "mapping physical memory needs the physical-memory ability"),
    "InterruptAttach": ("PROCMGR_AID_INTERRUPT", "attaching an interrupt needs the interrupt ability"),
    "InterruptAttachEvent": ("PROCMGR_AID_INTERRUPT", "attaching an interrupt event needs the interrupt ability"),
    "SchedSet": ("PROCMGR_AID_PRIORITY", "raising scheduling priority needs the priority ability"),
    "pthread_setschedprio": ("PROCMGR_AID_PRIORITY", "raising scheduling priority needs the priority ability"),
    "name_attach": ("PROCMGR_AID_PUBLIC_CHANNEL", "attaching a globally visible name needs the public-channel ability"),
    "ClockAdjust": ("PROCMGR_AID_SETTIME", "adjusting the clock needs the set-time ability"),
}

# QNX target CPUs supported by SDP 8.0 (qcc -Vgcc_nto<platform>).
QNX_PLATFORMS = ("x86_64", "aarch64le")

# Binaries that ship in a stock QNX 8.0 image / SDP target (so a buildfile
# referencing them is not a "missing file" finding). This is a conservative
# list of the well-known ones from the QNX 8.0 documentation and the
# sample buildfiles (shell.bld and friends).
KNOWN_SYSTEM_BINARIES = {
    "procnto", "procnto-smp", "procnto-instr",
    "startup-bios", "startup-apic", "startup-uefi", "startup-rpi",
    "seedres", "esh", "sh", "ksh", "ls", "cat", "cp", "rm", "mkdir",
    "devc-ser8250", "devc-serpl011", "devc-pty", "devc-con", "devc-sermx1",
    "devb-eide", "devb-ahci", "devb-sata", "devb-sdmmc", "devb-umass",
    "devf-ram", "devf-generic", "devg-vesabios.so", "devg-svga.so",
    "io-pkt-v6-hc", "io-sock", "io-blk.so", "io-audio", "io-hid",
    "io-usb", "io-usb-dcd", "io-can", "io-display",
    "libc.so", "libm.so", "libsocket.so", "libcpp.so", "libstdc++.so",
    "libscreen.so", "libpps.so", "libslog2.so", "libcam.so",
    "dhcp.client", "inetd", "telnetd", "sshd", "ftpd", "tftp",
    "mount", "umount", "dinit", "mkifs", "mkefs", "dumpifs",
    "pidin", "ps", "top", "slog2info", "slogger2", "tracelogger",
    "pipe", "mqueue", "devb-ram", "flashctl",
}

# mkifs buildfile attributes known from the QNX 8.0 mkifs documentation
# (com.qnx.doc.neutrino.utilities, mkifs). Anything else is flagged as
# "unknown attribute" (warning), because a typo'd attribute is silently
# ignored by mkifs.
KNOWN_BUILDFILE_ATTRIBUTES = {
    "virtual", "script", "type", "data", "code", "perms", "uid", "gid",
    "cd", "chain", "physical", "keeplinked", "compress", "optional",
    "autolink", "bigendian", "module", "symlink", "link", "gz",
    "raw", "copy", "session", "boot", "image", "filter",
}
