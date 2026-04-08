#include <new>
#ifdef _WIN32
#define EXPORT extern "C" __declspec(dllexport)
#else
#define EXPORT extern "C" __attribute__((visibility("default")))
#endif

struct Node {
    int data;
    Node* prev;
    Node* next;
};

static Node* g_head = nullptr;
static Node* g_tail = nullptr;
static int g_size = 0;

EXPORT void dll_create() {
    while (g_head) {
        Node* t = g_head;
        g_head = g_head->next;
        delete t;
    }
    g_head = nullptr;
    g_tail = nullptr;
    g_size = 0;
}

EXPORT int dll_is_empty() {
    return g_head == nullptr ? 1 : 0;
}

EXPORT int dll_size() {
    return g_size;
}

EXPORT int dll_add_to_end(int value) {
    Node* p = new(std::nothrow) Node;
    if (!p) return -1;
    p->data = value;
    p->next = nullptr;
    p->prev = g_tail;
    if (!g_head)
        g_head = p;
    else
        g_tail->next = p;
    g_tail = p;
    ++g_size;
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
            delete p;
            --g_size;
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

EXPORT void dll_clear() {
    dll_create();
}