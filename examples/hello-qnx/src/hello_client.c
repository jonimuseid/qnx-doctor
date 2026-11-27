/*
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
