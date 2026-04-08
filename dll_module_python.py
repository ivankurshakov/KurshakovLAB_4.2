class _Node:
    __slots__ = ('data', 'prev', 'next')
    def __init__(self, data):
        self.data = data
        self.prev = None
        self.next = None


class DoublyLinkedList:
    def __init__(self):
        self._head = None
        self._tail = None
        self._size = 0

    def is_empty(self):
        return self._head is None

    def size(self):
        return self._size

    def add_to_end(self, value):
        node = _Node(value)
        if self.is_empty():
            self._head = node
        else:
            self._tail.next = node
            node.prev = self._tail
        self._tail = node
        self._size += 1
        return f"Элемент {value} добавлен"

    def delete_by_value(self, value):
        if self.is_empty():
            raise ValueError("Список пуст")
        cur = self._head
        while cur is not None:
            if cur.data == value:
                if cur.prev:
                    cur.prev.next = cur.next
                else:
                    self._head = cur.next
                if cur.next:
                    cur.next.prev = cur.prev
                else:
                    self._tail = cur.prev
                self._size -= 1
                return f"Элемент {value} удалён"
            cur = cur.next
        raise ValueError(f"Элемент {value} не найден")

    def get_forward(self):
        result = []
        cur = self._head
        while cur:
            result.append(cur.data)
            cur = cur.next
        return result

    def get_backward(self):
        result = []
        cur = self._tail
        while cur:
            result.append(cur.data)
            cur = cur.prev
        return result

    def clear(self):
        self._head = None
        self._tail = None
        self._size = 0
        return "Список очищен"