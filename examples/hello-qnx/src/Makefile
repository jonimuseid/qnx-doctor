# src/Makefile — QNX 8.0 recursive Makefile style.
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
	$(CC) $(CFLAGS) -o $@ $< $(LDFLAGS)

hello_client: hello_client.c
	$(CC) $(CFLAGS) -o $@ $< $(LDFLAGS)

clean:
	rm -f $(TARGETS) *.o

install: all
	mkdir -p $(DESTDIR)/usr/bin
	cp $(TARGETS) $(DESTDIR)/usr/bin/
