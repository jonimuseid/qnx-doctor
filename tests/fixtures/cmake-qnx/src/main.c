/* main.c — CMake QNX project (test fixture): slog2 + QNX timer. */
#include <stdio.h>
#include <sys/neutrino.h>
#include <sys/slog2.h>

int main(void)
{
    slog2_buffer_t buffer;
    if (slog2_register(&buffer, "sensor", NULL, 0) != 0) {
        return 1;
    }
    slog2f(&buffer, 0, 0, "sensor started");
    timer_t timer;
    struct sigevent ev;
    SIGEV_PULSE_INIT(&ev, 0, SIGEV_PULSE_PRIO_INHERIT, 1, 0);
    if (TimerCreate(CLOCK_MONOTONIC, &ev, &timer) != EOK) {
        return 1;
    }
    printf("sensor running\n");
    return 0;
}
