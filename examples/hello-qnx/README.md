# hello-qnx

A minimal QNX 8.0 resource manager, scaffolded by `qnx-doctor init`.

## What it is

- `src/hello_resmgr.c` — a resource manager that publishes `/dev/hello`.
  Reading it returns `hello from QNX`. It uses the documented QNX
  pattern: `dispatch_create()` → `resmgr_attach()` →
  `dispatch_block()` / `dispatch_handler()` loop.
- `src/hello_client.c` — a client that opens `/dev/hello` and prints
  the greeting.
- `hello-qnx.bld` — an mkifs buildfile for a QEMU x86_64 boot image.

## Build (needs QNX SDP 8.0, free for non-commercial use via QNX Everywhere)

```sh
# From the SDP environment (QNX_HOST and QNX_TARGET set):
make PLATFORM=aarch64le   # or PLATFORM=x86_64
```

## Run on QEMU (x86_64)

```sh
mkifs -v hello-qnx.bld hello-qnx.ifs
qemu-system-x86_64 -kernel hello-qnx.ifs -m 512 -serial mon:stdio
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
