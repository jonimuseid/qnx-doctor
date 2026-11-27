# bad-qnx — a project with deliberate QNX problems (test fixture).
# Plain gcc, no QNX variables, no target CPU.
CC = gcc
CFLAGS = -Wall -O2
TARGETS = server

all: $(TARGETS)

server: src/server.c
	$(CC) $(CFLAGS) -o $@ $<

clean:
	rm -f $(TARGETS)
