#include <stdlib.h>
#ifdef _WIN32
#define EXPORT __declspec(dllexport)
#else
#define EXPORT __attribute__((visibility("default")))
#endif

typedef struct Node {
    int data;
    struct Node* prev;
    struct Node* next;
} Node;

static Node* g_head = NULL;
static Node* g_tail = NULL;
static int g_size = 0;

EXPORT void dll_create(void) {
    Node* p = g_head;
    while (p) {
        Node* t = p;
        p = p->next;
        free(t);
    }
    g_head = NULL;
    g_tail = NULL;
    g_size = 0;
}

EXPORT int dll_is_empty(void) {
    return g_head == NULL ? 1 : 0;
}

EXPORT int dll_size(void) {
    return g_size;
}

EXPORT int dll_add_to_end(int value) {
    Node* p = (Node*)malloc(sizeof(Node));
    if (!p) return -1;
    p->data = value;
    p->next = NULL;
    p->prev = g_tail;
    if (!g_head)
        g_head = p;
    else
        g_tail->next = p;
    g_tail = p;
    g_size++;
    return 0;
}

EXPORT int dll_delete_by_value(int value) {
    Node* p = g_head;
    while (p) {
        if (p->data == value) {
            if (p->prev)
                p->prev->next = p->next;
            else
                g_head = p->next;
            if (p->next)
                p->next->prev = p->prev;
            else
                g_tail = p->prev;
            free(p);
            g_size--;
            return 0;
        }
        p = p->next;
    }
    return -1;
}

EXPORT int dll_get_forward(int* buf, int buf_size) {
    Node* p = g_head;
    int i = 0;
    while (p && i < buf_size) {
        buf[i++] = p->data;
        p = p->next;
    }
    return i;
}

EXPORT int dll_get_backward(int* buf, int buf_size) {
    Node* p = g_tail;
    int i = 0;
    while (p && i < buf_size) {
        buf[i++] = p->data;
        p = p->prev;
    }
    return i;
}

EXPORT void dll_clear(void) {
    dll_create();
}