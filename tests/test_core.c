#include "../core/dynlib.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>

int main(void) {
    DynVector *v = vec_create(2);
    assert(v != NULL);
    assert(v->capacity == 2);

    assert(vec_push(v, 10) == DYN_OK);
    assert(vec_push(v, 20) == DYN_OK);
    assert(vec_push(v, 30) == DYN_OK);
    assert(v->capacity == 4);
    assert(v->size == 3);

    int out = 0;
    assert(vec_get(v, 5, &out) == DYN_ERR_OOB);
    assert(vec_insert(v, 1, 99) == DYN_OK);
    assert(vec_get(v, 1, &out) == DYN_OK && out == 99);

    assert(vec_remove(v, 1, &out) == DYN_OK && out == 99);
    assert(vec_shrink_to_fit(v) == DYN_OK);
    assert(v->capacity == 3);
    vec_free(v);

    DynString *s = str_create("Systems");
    assert(s != NULL);
    assert(str_append(s, " Programming") == DYN_OK);
    assert(str_insert(s, 7, " C") == DYN_OK);
    assert(strcmp(str_cstr(s), "Systems C Programming") == 0);

    char ch = 0;
    assert(str_char_at(s, 100, &ch) == DYN_ERR_OOB);
    assert(str_erase(s, 7, 2) == DYN_OK);
    assert(strcmp(str_cstr(s), "Systems Programming") == 0);
    str_free(s);

    assert(mem_active_allocations() == 0);
    assert(mem_total_bytes() == 0);

    printf("ALL C CORE TESTS PASSED | Active Allocations: %zu\n", mem_active_allocations());
    return 0;
}
