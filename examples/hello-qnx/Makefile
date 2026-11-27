# hello-qnx — top-level Makefile (QNX 8.0 recursive style).
# Cross-compile with the QNX SDP:  make PLATFORM=aarch64le
# (or PLATFORM=x86_64). Needs QNX_HOST and QNX_TARGET from the SDP.
PLATFORM ?= aarch64le

.PHONY: all clean install

all:
	$(MAKE) -C src PLATFORM=$(PLATFORM)

clean:
	$(MAKE) -C src clean

install: all
	$(MAKE) -C src install PLATFORM=$(PLATFORM)
