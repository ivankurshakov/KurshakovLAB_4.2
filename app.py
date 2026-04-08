import tkinter as tk
from tkinter import ttk
import ctypes
import platform
import os
from dll_module_python import DoublyLinkedList as PyDLL

def get_lib_extension():
    system = platform.system()
    if system == "Windows":
        return ".dll"
    elif system == "Darwin":
        return ".dylib"
    return ".so"


class DllWrapper:
    def __init__(self, lib_path):
        self._lib = ctypes.CDLL(os.path.abspath(lib_path))

        self._lib.dll_create.restype = None
        self._lib.dll_create.argtypes = []
        self._lib.dll_is_empty.restype = ctypes.c_int
        self._lib.dll_is_empty.argtypes = []
        self._lib.dll_size.restype = ctypes.c_int
        self._lib.dll_size.argtypes = []
        self._lib.dll_add_to_end.restype = ctypes.c_int
        self._lib.dll_add_to_end.argtypes = [ctypes.c_int]
        self._lib.dll_delete_by_value.restype = ctypes.c_int
        self._lib.dll_delete_by_value.argtypes = [ctypes.c_int]
        self._lib.dll_get_forward.restype = ctypes.c_int
        self._lib.dll_get_forward.argtypes = [ctypes.POINTER(ctypes.c_int), ctypes.c_int]
        self._lib.dll_get_backward.restype = ctypes.c_int
        self._lib.dll_get_backward.argtypes = [ctypes.POINTER(ctypes.c_int), ctypes.c_int]
        self._lib.dll_clear.restype = None
        self._lib.dll_clear.argtypes = []

        self._lib.dll_create()

    def is_empty(self):
        return self._lib.dll_is_empty() == 1

    def size(self):
        return self._lib.dll_size()

    def add_to_end(self, value):
        self._lib.dll_add_to_end(value)
        return f"Элемент {value} добавлен"

    def delete_by_value(self, value):
        if self.is_empty():
            raise ValueError("Список пуст")
        rc = self._lib.dll_delete_by_value(value)
        if rc != 0:
            raise ValueError(f"Элемент {value} не найден")
        return f"Элемент {value} удалён"

    def get_forward(self):
        n = self.size()
        if n == 0:
            return []
        buf = (ctypes.c_int * n)()
        count = self._lib.dll_get_forward(buf, n)
        return list(buf[:count])

    def get_backward(self):
        n = self.size()
        if n == 0:
            return []
        buf = (ctypes.c_int * n)()
        count = self._lib.dll_get_backward(buf, n)
        return list(buf[:count])

    def clear(self):
        self._lib.dll_clear()
        return "Список очищен"


class App:
    def __init__(self, root):
        self.root = root
        self.root.title("Двусвязный список")
        self.root.geometry("900x500")

        self.backends = {}
        self._init_backends()
        self.current_backend = "Python"
        self.dll = self.backends["Python"]
        self.show_reverse = False

        self._build_ui()
        self._draw_list()

    def _init_backends(self):
        self.backends["Python"] = PyDLL()
        ext = get_lib_extension()
        base = os.path.dirname(os.path.abspath(__file__))
        libs = [
            ("C", f"dll_c{ext}"),
            ("C++", f"dll_cpp{ext}"),
            ("Pascal", f"dll_pascal{ext}"),
        ]
        for name, filename in libs:
            path = os.path.join(base, filename)
            if os.path.exists(path):
                self.backends[name] = DllWrapper(path)

    def _build_ui(self):
        top = tk.Frame(self.root)
        top.pack(fill=tk.X, padx=5, pady=5)
        tk.Label(top, text="Двусвязный список",
                 font=("Arial", 14, "bold")).pack(side=tk.LEFT)

        self.backend_var = tk.StringVar(value=self.current_backend)
        combo = ttk.Combobox(top, textvariable=self.backend_var,
                             values=list(self.backends.keys()),
                             state="readonly", width=15)
        combo.pack(side=tk.RIGHT)
        combo.bind("<<ComboboxSelected>>", self._change_backend)
        tk.Label(top, text="Модуль:").pack(side=tk.RIGHT, padx=5)

        main = tk.Frame(self.root)
        main.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        left = tk.Frame(main, width=200)
        left.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 5))
        left.pack_propagate(False)

        tk.Label(left, text="Значение:").pack(anchor=tk.W, padx=5, pady=(10, 0))
        self.entry = tk.Entry(left, font=("Arial", 11))
        self.entry.pack(fill=tk.X, padx=5, pady=5)
        self.entry.bind("<Return>", lambda e: self._add())

        buttons = [
            ("1. Добавить элемент", self._add),
            ("2. Удалить элемент", self._delete),
            ("3. Показать список", self._show_forward),
            ("4. Обратный порядок", self._show_backward),
            ("5. Очистить список", self._clear),
            ("6. Выход", self.root.quit),
        ]
        for text, cmd in buttons:
            tk.Button(left, text=text, command=cmd, width=22).pack(padx=5, pady=2)

        self.canvas = tk.Canvas(main, bg="white", bd=1, relief=tk.SUNKEN)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.status = tk.Label(self.root, text="Готов", anchor=tk.W)
        self.status.pack(fill=tk.X, padx=5, pady=3)

    def _get_value(self):
        return int(self.entry.get().strip())

    def _add(self):
        try:
            val = self._get_value()
            self.dll.add_to_end(val)
            self.entry.delete(0, tk.END)
            self.status.config(text=f"Добавлено: {val}", fg="green")
            self._draw_list()
        except Exception as e:
            self.status.config(text=str(e), fg="red")

    def _delete(self):
        try:
            val = self._get_value()
            self.dll.delete_by_value(val)
            self.entry.delete(0, tk.END)
            self.status.config(text=f"Удалено: {val}", fg="green")
            self._draw_list()
        except Exception as e:
            self.status.config(text=str(e), fg="red")

    def _show_forward(self):
        self.show_reverse = False
        self.status.config(text="Прямой порядок", fg="black")
        self._draw_list()

    def _show_backward(self):
        self.show_reverse = True
        self.status.config(text="Обратный порядок", fg="black")
        self._draw_list()

    def _clear(self):
        self.dll.clear()
        self.show_reverse = False
        self.status.config(text="Список очищен", fg="green")
        self._draw_list()

    def _change_backend(self, event=None):
        name = self.backend_var.get()
        self.current_backend = name
        self.dll = self.backends[name]
        self.status.config(text=f"Модуль: {name}", fg="green")
        self._draw_list()

    def _draw_list(self):
        self.canvas.delete("all")
        if self.show_reverse:
            elements = self.dll.get_backward()
        else:
            elements = self.dll.get_forward()
        n = len(elements)
        cw = self.canvas.winfo_width() or 600
        ch = self.canvas.winfo_height() or 400

        if n == 0:
            self.canvas.create_text(cw // 2, ch // 2, text="Список пуст",
                                    font=("Arial", 14), fill="gray")
            return

        node_w, node_h, gap = 60, 36, 40
        total = n * node_w + (n - 1) * gap

        if total > cw - 60:
            scale = (cw - 60) / total
            node_w = int(node_w * scale)
            node_h = int(node_h * scale)
            gap = int(gap * scale)
            total = n * node_w + (n - 1) * gap

        sx = (cw - total) // 2
        cy = ch // 2

        self.canvas.create_text(sx - gap, cy, text="NULL",
                                font=("Courier", 8), fill="gray")

        for i, val in enumerate(elements):
            x = sx + i * (node_w + gap)
            y = cy - node_h // 2
            self.canvas.create_rectangle(x, y, x + node_w, y + node_h,
                                         fill="#5b9bd5", outline="#2e75b6", width=2)
            self.canvas.create_text(x + node_w // 2, y + node_h // 2,
                                    text=str(val),
                                    font=("Courier", 10, "bold"), fill="white")
            self.canvas.create_text(x + node_w // 2, y - 10,
                                    text=f"[{i}]",
                                    font=("Courier", 8), fill="gray")

        for i in range(n - 1):
            x1 = sx + i * (node_w + gap) + node_w
            x2 = sx + (i + 1) * (node_w + gap)
            self.canvas.create_line(x1, cy - 3, x2, cy - 3,
                                    fill="gray", width=2, arrow=tk.LAST)
            self.canvas.create_line(x2, cy + 3, x1, cy + 3,
                                    fill="pink", width=2, arrow=tk.LAST)

        null_rx = sx + (n - 1) * (node_w + gap) + node_w + gap
        self.canvas.create_text(null_rx, cy, text="NULL",
                                font=("Courier", 8), fill="gray")

        self.canvas.create_line(sx, cy + 3, sx - gap + 15, cy + 3,
                                fill="pink", width=2, arrow=tk.LAST)
        x_last = sx + (n - 1) * (node_w + gap) + node_w
        self.canvas.create_line(x_last, cy - 3, null_rx - 15, cy - 3,
                                fill="gray", width=2, arrow=tk.LAST)

        head_x = sx + node_w // 2
        tail_x = sx + (n - 1) * (node_w + gap) + node_w // 2
        ly = cy + node_h // 2 + 22

        h = "tail" if self.show_reverse else "head"
        t = "head" if self.show_reverse else "tail"

        self.canvas.create_text(head_x, ly, text=h,
                                font=("Arial", 9, "bold"), fill="green")
        self.canvas.create_line(head_x, ly - 8, head_x, cy + node_h // 2 + 2,
                                fill="green", width=2, arrow=tk.LAST)
        if n > 1:
            self.canvas.create_text(tail_x, ly, text=t,
                                    font=("Arial", 9, "bold"), fill="orange")
            self.canvas.create_line(tail_x, ly - 8, tail_x, cy + node_h // 2 + 2,
                                    fill="orange", width=2, arrow=tk.LAST)


def main():
    root = tk.Tk()
    app = App(root)
    app.canvas.bind("<Configure>", lambda e: app._draw_list())
    root.mainloop()


if __name__ == "__main__":
    main()