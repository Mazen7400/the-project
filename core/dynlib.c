#include "dynlib.h"
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

static size_t g_active_allocs = 0;
static size_t g_total_bytes = 0;

static void* tracked_malloc(size_t bytes) {
    void *ptr = malloc(bytes);
    if (ptr) {
        g_active_allocs++;
        g_total_bytes += bytes;
    }
    return ptr;
}

static void* tracked_realloc(void *ptr, size_t old_bytes, size_t new_bytes) {
    void *new_ptr = realloc(ptr, new_bytes);
    if (new_ptr) {
        if (!ptr) g_active_allocs++;
        g_total_bytes = g_total_bytes - old_bytes + new_bytes;
    }
    return new_ptr;
}

static void tracked_free(void *ptr, size_t bytes) {
    if (ptr) {
        free(ptr);
        if (g_active_allocs > 0) g_active_allocs--;
        if (g_total_bytes >= bytes) g_total_bytes -= bytes;
    }
}

size_t mem_active_allocations(void) { return g_active_allocs; }
size_t mem_total_bytes(void) { return g_total_bytes; }

DynVector* vec_create(size_t initial_capacity) {
    if (initial_capacity == 0) initial_capacity = 4;
    DynVector *v = (DynVector*)tracked_malloc(sizeof(DynVector));
    if (!v) return NULL;

    v->data = (int*)tracked_malloc(initial_capacity * sizeof(int));
    if (!v->data) {
        tracked_free(v, sizeof(DynVector));
        return NULL;
    }
    v->size = 0;
    v->capacity = initial_capacity;
    return v;
}

static DynStatus vec_grow_if_needed(DynVector *v) {
    if (v->size < v->capacity) return DYN_OK;
    if (v->capacity > SIZE_MAX / (2 * sizeof(int))) return DYN_ERR_ALLOC;

    size_t new_cap = v->capacity * 2;
    int *new_data = (int*)tracked_realloc(
        v->data, v->capacity * sizeof(int), new_cap * sizeof(int)
    );
    if (!new_data) return DYN_ERR_ALLOC;

    v->data = new_data;
    v->capacity = new_cap;
    return DYN_OK;
}

DynStatus vec_push(DynVector *v, int value) {
    if (!v) return DYN_ERR_NULL;
    DynStatus st = vec_grow_if_needed(v);
    if (st != DYN_OK) return st;
    v->data[v->size++] = value;
    return DYN_OK;
}

DynStatus vec_pop(DynVector *v, int *out_value) {
    if (!v) return DYN_ERR_NULL;
    if (v->size == 0) return DYN_ERR_EMPTY;
    v->size--;
    if (out_value) *out_value = v->data[v->size];
    return DYN_OK;
}

DynStatus vec_get(const DynVector *v, size_t index, int *out_value) {
    if (!v || !out_value) return DYN_ERR_NULL;
    if (index >= v->size) return DYN_ERR_OOB;
    *out_value = v->data[index];
    return DYN_OK;
}

DynStatus vec_set(DynVector *v, size_t index, int value) {
    if (!v) return DYN_ERR_NULL;
    if (index >= v->size) return DYN_ERR_OOB;
    v->data[index] = value;
    return DYN_OK;
}

DynStatus vec_insert(DynVector *v, size_t index, int value) {
    if (!v) return DYN_ERR_NULL;
    if (index > v->size) return DYN_ERR_OOB;
    DynStatus st = vec_grow_if_needed(v);
    if (st != DYN_OK) return st;

    if (index < v->size) {
        memmove(&v->data[index + 1], &v->data[index], (v->size - index) * sizeof(int));
    }
    v->data[index] = value;
    v->size++;
    return DYN_OK;
}

DynStatus vec_remove(DynVector *v, size_t index, int *out_value) {
    if (!v) return DYN_ERR_NULL;
    if (index >= v->size) return DYN_ERR_OOB;
    if (out_value) *out_value = v->data[index];
    if (index + 1 < v->size) {
        memmove(&v->data[index], &v->data[index + 1], (v->size - index - 1) * sizeof(int));
    }
    v->size--;
    return DYN_OK;
}

DynStatus vec_shrink_to_fit(DynVector *v) {
    if (!v) return DYN_ERR_NULL;
    size_t target = v->size > 0 ? v->size : 1;
    if (target == v->capacity) return DYN_OK;

    int *new_data = (int*)tracked_realloc(
        v->data, v->capacity * sizeof(int), target * sizeof(int)
    );
    if (!new_data) return DYN_ERR_ALLOC;

    v->data = new_data;
    v->capacity = target;
    return DYN_OK;
}

void vec_free(DynVector *v) {
    if (!v) return;
    tracked_free(v->data, v->capacity * sizeof(int));
    tracked_free(v, sizeof(DynVector));
}

DynString* str_create(const char *init) {
    size_t len = init ? strlen(init) : 0;
    size_t cap = len + 16;

    DynString *s = (DynString*)tracked_malloc(sizeof(DynString));
    if (!s) return NULL;

    s->data = (char*)tracked_malloc(cap);
    if (!s->data) {
        tracked_free(s, sizeof(DynString));
        return NULL;
    }
    if (len > 0) memcpy(s->data, init, len);
    s->data[len] = '\0';
    s->length = len;
    s->capacity = cap;
    return s;
}

static DynStatus str_ensure_capacity(DynString *s, size_t required_len) {
    if (required_len + 1 <= s->capacity) return DYN_OK;
    size_t new_cap = s->capacity * 2;
    while (new_cap < required_len + 1) {
        if (new_cap > SIZE_MAX / 2) return DYN_ERR_ALLOC;
        new_cap *= 2;
    }
    char *new_data = (char*)tracked_realloc(s->data, s->capacity, new_cap);
    if (!new_data) return DYN_ERR_ALLOC;

    s->data = new_data;
    s->capacity = new_cap;
    return DYN_OK;
}

DynStatus str_append(DynString *s, const char *suffix) {
    if (!s || !suffix) return DYN_ERR_NULL;
    size_t add_len = strlen(suffix);
    DynStatus st = str_ensure_capacity(s, s->length + add_len);
    if (st != DYN_OK) return st;

    memcpy(s->data + s->length, suffix, add_len + 1);
    s->length += add_len;
    return DYN_OK;
}

DynStatus str_insert(DynString *s, size_t index, const char *sub) {
    if (!s || !sub) return DYN_ERR_NULL;
    if (index > s->length) return DYN_ERR_OOB;

    size_t sub_len = strlen(sub);
    DynStatus st = str_ensure_capacity(s, s->length + sub_len);
    if (st != DYN_OK) return st;

    memmove(s->data + index + sub_len, s->data + index, s->length - index + 1);
    memcpy(s->data + index, sub, sub_len);
    s->length += sub_len;
    return DYN_OK;
}

DynStatus str_erase(DynString *s, size_t index, size_t count) {
    if (!s) return DYN_ERR_NULL;
    if (index > s->length || count > s->length - index) return DYN_ERR_OOB;

    memmove(s->data + index, s->data + index + count, s->length - index - count + 1);
    s->length -= count;
    return DYN_OK;
}

DynStatus str_char_at(const DynString *s, size_t index, char *out_char) {
    if (!s || !out_char) return DYN_ERR_NULL;
    if (index >= s->length) return DYN_ERR_OOB;
    *out_char = s->data[index];
    return DYN_OK;
}

const char* str_cstr(const DynString *s) {
    return s ? s->data : "";
}

void str_free(DynString *s) {
    if (!s) return;
    tracked_free(s->data, s->capacity);
    tracked_free(s, sizeof(DynString));
}
