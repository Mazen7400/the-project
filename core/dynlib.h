#ifndef DYNLIB_H
#define DYNLIB_H

#include <stddef.h>

#ifdef _WIN32
  #define EXPORT __declspec(dllexport)
#else
  #define EXPORT
#endif

typedef enum {
    DYN_OK = 0,
    DYN_ERR_NULL = 1,
    DYN_ERR_OOB = 2,
    DYN_ERR_ALLOC = 3,
    DYN_ERR_EMPTY = 4
} DynStatus;

typedef struct {
    int *data;
    size_t size;
    size_t capacity;
} DynVector;

typedef struct {
    char *data;
    size_t length;
    size_t capacity;
} DynString;

EXPORT DynVector* vec_create(size_t initial_capacity);
EXPORT DynStatus  vec_push(DynVector *v, int value);
EXPORT DynStatus  vec_pop(DynVector *v, int *out_value);
EXPORT DynStatus  vec_get(const DynVector *v, size_t index, int *out_value);
EXPORT DynStatus  vec_set(DynVector *v, size_t index, int value);
EXPORT DynStatus  vec_insert(DynVector *v, size_t index, int value);
EXPORT DynStatus  vec_remove(DynVector *v, size_t index, int *out_value);
EXPORT DynStatus  vec_shrink_to_fit(DynVector *v);
EXPORT void       vec_free(DynVector *v);

EXPORT DynString* str_create(const char *init);
EXPORT DynStatus  str_append(DynString *s, const char *suffix);
EXPORT DynStatus  str_insert(DynString *s, size_t index, const char *sub);
EXPORT DynStatus  str_erase(DynString *s, size_t index, size_t count);
EXPORT DynStatus  str_char_at(const DynString *s, size_t index, char *out_char);
EXPORT const char* str_cstr(const DynString *s);
EXPORT void       str_free(DynString *s);

EXPORT size_t     mem_active_allocations(void);
EXPORT size_t     mem_total_bytes(void);

#endif
