# good-qnx — a clean QNX 8.0 project (test fixture, written for qnx-doctor).
# Every QNX pattern here follows the public QNX 8.0 documentation.
PLATFORM ?= aarch64le

ifdef QNX_HOST
CC = qcc -Vgcc_nto$(PLATFORM)
CFLAGS += -I$(QNX_TARGET)/usr/include -D_QNX_SOURCE
else
CC = gcc
endif

CFLAGS += -Wall -O2
TARGETS = server client

all: $(TARGETS)

server: src/server.c
	$(CC) $(CFLAGS) -o $@ $<

client: src/client.c
	$(CC) $(CFLAGS) -o $@ $<

clean:
	rm -f $(TARGETS)
