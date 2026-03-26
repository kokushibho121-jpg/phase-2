#include <stdint.h>
#include <stdlib.h>

#ifdef _WIN32
#define API __declspec(dllexport)
#else
#define API
#endif

typedef struct {
    int second;
    double memory_mb;
    double cpu_percent;
    uint32_t random_state;
    int history_size;
    int count;
    double* memory_history;
} MonitorState;

typedef struct {
    int second;
    double memory_mb;
    double cpu_percent;
    int score;
    int leak;
} MonitorData;

static double clamp(double value, double minimum, double maximum) {
    if (value < minimum) {
        return minimum;
    }
    if (value > maximum) {
        return maximum;
    }
    return value;
}

static uint32_t next_random_raw(MonitorState* state) {
    state->random_state = state->random_state * 1664525u + 1013904223u;
    return state->random_state;
}

static double random_range(MonitorState* state, double minimum, double maximum) {
    double part = (double)(next_random_raw(state) & 0x00FFFFFFu) / (double)0x01000000u;
    return minimum + (maximum - minimum) * part;
}

static void push_memory(MonitorState* state, double memory_mb) {
    int i;

    if (state->count < state->history_size) {
        state->memory_history[state->count] = memory_mb;
        state->count += 1;
        return;
    }

    for (i = 1; i < state->history_size; i++) {
        state->memory_history[i - 1] = state->memory_history[i];
    }

    state->memory_history[state->history_size - 1] = memory_mb;
}

static double average_memory(MonitorState* state) {
    int i;
    double total = 0.0;

    if (state->count == 0) {
        return 0.0;
    }

    for (i = 0; i < state->count; i++) {
        total += state->memory_history[i];
    }

    return total / state->count;
}

API int init_monitor(MonitorState* state, unsigned int seed) {
    if (!state) {
        return 0;
    }

    state->second = 0;
    state->memory_mb = 240.0;
    state->cpu_percent = 25.0;
    state->random_state = seed == 0 ? 1u : seed;
    state->history_size = 5;
    state->count = 0;
    state->memory_history = (double*)malloc((size_t)state->history_size * sizeof(double));

    if (!state->memory_history) {
        return 0;
    }

    return 1;
}

API void free_monitor(MonitorState* state) {
    if (!state) {
        return;
    }

    free(state->memory_history);
    state->memory_history = NULL;
    state->count = 0;
}

API int next_monitor_data(MonitorState* state, double threshold, MonitorData* out) {
    int score = 0;
    double avg;

    if (!state || !out || !state->memory_history) {
        return 0;
    }

    if (threshold <= 0.0) {
        threshold = 500.0;
    }

    state->second += 1;
    state->memory_mb += random_range(state, -4.0, 10.0);
    state->cpu_percent += random_range(state, -3.0, 7.0);

    state->memory_mb = clamp(state->memory_mb, 180.0, 700.0);
    state->cpu_percent = clamp(state->cpu_percent, 5.0, 100.0);

    push_memory(state, state->memory_mb);
    avg = average_memory(state);

    if (state->memory_mb > threshold) {
        score += 40;
    }
    if (state->cpu_percent > 70.0) {
        score += 20;
    }
    if (avg > threshold * 0.90) {
        score += 20;
    }
    if (state->count >= 2 && state->memory_history[state->count - 1] > state->memory_history[0]) {
        score += 20;
    }
    if (score > 100) {
        score = 100;
    }

    out->second = state->second;
    out->memory_mb = state->memory_mb;
    out->cpu_percent = state->cpu_percent;
    out->score = score;
    out->leak = score >= 60;
    return 1;
}
