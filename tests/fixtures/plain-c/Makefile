# plain-c — an ordinary Linux C project with no QNX connection.
CC = gcc
CFLAGS = -Wall -O2

all: app

app: main.c
	$(CC) $(CFLAGS) -o $@ $<

clean:
	rm -f app
