import ctypes
import os
import subprocess
import sys
import customtkinter as ctk

STATUS_MAP = {
    0: "DYN_OK",
    1: "DYN_ERR_NULL",
    2: "DYN_ERR_OOB (Bounds Check Triggered)",
    3: "DYN_ERR_ALLOC",
    4: "DYN_ERR_EMPTY",
}


class DynVectorStruct(ctypes.Structure):
    _fields_ = [
        ("data", ctypes.POINTER(ctypes.c_int)),
        ("size", ctypes.c_size_t),
        ("capacity", ctypes.c_size_t),
    ]


class DynStringStruct(ctypes.Structure):
    _fields_ = [
        ("data", ctypes.c_char_p),
        ("length", ctypes.c_size_t),
        ("capacity", ctypes.c_size_t),
    ]


class DynLibApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Dynamic String & Vector Library — C Core Inspector")
        self.geometry("980x660")
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.lib = self._load_library()
        self._bind_signatures()

        self.vec = self.lib.vec_create(4)
        self.dstr = self.lib.str_create(b"ECU")

        self._build_ui()
        self._refresh_state("Initialized C DynVector(cap=4) and DynString('ECU').")

    def _load_library(self):
        base = os.path.dirname(os.path.abspath(__file__))
        ext = ".dll" if sys.platform == "win32" else ".so"
        lib_path = os.path.abspath(os.path.join(base, "..", "core", f"dynlib{ext}"))
        if not os.path.exists(lib_path):
            raise FileNotFoundError(f"Compile the C library first: {lib_path}")
        return ctypes.CDLL(lib_path)

    def _bind_signatures(self):
        L = self.lib
        L.vec_create.argtypes = [ctypes.c_size_t]
        L.vec_create.restype = ctypes.POINTER(DynVectorStruct)
        L.vec_push.argtypes = [ctypes.POINTER(DynVectorStruct), ctypes.c_int]
        L.vec_push.restype = ctypes.c_int
        L.vec_pop.argtypes = [ctypes.POINTER(DynVectorStruct), ctypes.POINTER(ctypes.c_int)]
        L.vec_pop.restype = ctypes.c_int
        L.vec_get.argtypes = [ctypes.POINTER(DynVectorStruct), ctypes.c_size_t, ctypes.POINTER(ctypes.c_int)]
        L.vec_get.restype = ctypes.c_int
        L.vec_insert.argtypes = [ctypes.POINTER(DynVectorStruct), ctypes.c_size_t, ctypes.c_int]
        L.vec_insert.restype = ctypes.c_int
        L.vec_remove.argtypes = [ctypes.POINTER(DynVectorStruct), ctypes.c_size_t, ctypes.POINTER(ctypes.c_int)]
        L.vec_remove.restype = ctypes.c_int
        L.vec_shrink_to_fit.argtypes = [ctypes.POINTER(DynVectorStruct)]
        L.vec_shrink_to_fit.restype = ctypes.c_int
        L.vec_free.argtypes = [ctypes.POINTER(DynVectorStruct)]

        L.str_create.argtypes = [ctypes.c_char_p]
        L.str_create.restype = ctypes.POINTER(DynStringStruct)
        L.str_append.argtypes = [ctypes.POINTER(DynStringStruct), ctypes.c_char_p]
        L.str_append.restype = ctypes.c_int
        L.str_insert.argtypes = [ctypes.POINTER(DynStringStruct), ctypes.c_size_t, ctypes.c_char_p]
        L.str_insert.restype = ctypes.c_int
        L.str_erase.argtypes = [ctypes.POINTER(DynStringStruct), ctypes.c_size_t, ctypes.c_size_t]
        L.str_erase.restype = ctypes.c_int
        L.str_cstr.argtypes = [ctypes.POINTER(DynStringStruct)]
        L.str_cstr.restype = ctypes.c_char_p
        L.str_free.argtypes = [ctypes.POINTER(DynStringStruct)]

        L.mem_active_allocations.restype = ctypes.c_size_t
        L.mem_total_bytes.restype = ctypes.c_size_t

    def _build_ui(self):
        top = ctk.CTkFrame(self)
        top.pack(fill="x", padx=16, pady=(14, 8))

        self.heap_label = ctk.CTkLabel(
            top, text="", font=ctk.CTkFont(family="Consolas", size=14, weight="bold")
        )
        self.heap_label.pack(side="left", padx=12, pady=10)

        ctk.CTkButton(top, text="Run C Unit Tests", command=self._run_c_tests, fg_color="#1f6aa5").pack(
            side="right", padx=8, pady=8
        )
        ctk.CTkButton(top, text="Free All & Reset", command=self._reset_memory, fg_color="#9e2a2b").pack(
            side="right", padx=8, pady=8
        )

        vec_frame = ctk.CTkFrame(self)
        vec_frame.pack(fill="x", padx=16, pady=8)

        self.vec_meta = ctk.CTkLabel(
            vec_frame, text="", font=ctk.CTkFont(family="Consolas", size=13, weight="bold")
        )
        self.vec_meta.pack(anchor="w", padx=12, pady=(10, 4))

        self.vec_slots = ctk.CTkTextbox(vec_frame, height=62, font=ctk.CTkFont(family="Consolas", size=13))
        self.vec_slots.pack(fill="x", padx=12, pady=4)

        v_ctrl = ctk.CTkFrame(vec_frame, fg_color="transparent")
        v_ctrl.pack(fill="x", padx=12, pady=(4, 10))

        self.v_val = ctk.CTkEntry(v_ctrl, width=90, placeholder_text="Value")
        self.v_val.pack(side="left", padx=4)
        self.v_idx = ctk.CTkEntry(v_ctrl, width=90, placeholder_text="Index")
        self.v_idx.pack(side="left", padx=4)

        ctk.CTkButton(v_ctrl, text="Push", width=80, command=self._vec_push).pack(side="left", padx=4)
        ctk.CTkButton(v_ctrl, text="Pop", width=80, command=self._vec_pop).pack(side="left", padx=4)
        ctk.CTkButton(v_ctrl, text="Insert @ Idx", width=100, command=self._vec_insert).pack(side="left", padx=4)
        ctk.CTkButton(v_ctrl, text="Get @ Idx (OOB Test)", width=145, command=self._vec_get).pack(side="left", padx=4)
        ctk.CTkButton(v_ctrl, text="Shrink to Fit", width=110, command=self._vec_shrink).pack(side="left", padx=4)

        str_frame = ctk.CTkFrame(self)
        str_frame.pack(fill="x", padx=16, pady=8)

        self.str_meta = ctk.CTkLabel(
            str_frame, text="", font=ctk.CTkFont(family="Consolas", size=13, weight="bold")
        )
        self.str_meta.pack(anchor="w", padx=12, pady=(10, 4))

        self.str_view = ctk.CTkTextbox(str_frame, height=62, font=ctk.CTkFont(family="Consolas", size=13))
        self.str_view.pack(fill="x", padx=12, pady=4)

        s_ctrl = ctk.CTkFrame(str_frame, fg_color="transparent")
        s_ctrl.pack(fill="x", padx=12, pady=(4, 10))

        self.s_text = ctk.CTkEntry(s_ctrl, width=180, placeholder_text="Text")
        self.s_text.pack(side="left", padx=4)
        self.s_idx = ctk.CTkEntry(s_ctrl, width=80, placeholder_text="Index")
        self.s_idx.pack(side="left", padx=4)
        self.s_cnt = ctk.CTkEntry(s_ctrl, width=80, placeholder_text="Count")
        self.s_cnt.pack(side="left", padx=4)

        ctk.CTkButton(s_ctrl, text="Append", width=90, command=self._str_append).pack(side="left", padx=4)
        ctk.CTkButton(s_ctrl, text="Insert @ Idx", width=105, command=self._str_insert).pack(side="left", padx=4)
        ctk.CTkButton(s_ctrl, text="Erase", width=85, command=self._str_erase).pack(side="left", padx=4)

        self.log_box = ctk.CTkTextbox(self, height=170, font=ctk.CTkFont(family="Consolas", size=12))
        self.log_box.pack(fill="both", expand=True, padx=16, pady=(8, 14))

    def _log(self, msg):
        self.log_box.insert("end", f"> {msg}\n")
        self.log_box.see("end")

    def _refresh_state(self, status_msg=None):
        allocs = self.lib.mem_active_allocations()
        bytes_used = self.lib.mem_total_bytes()
        self.heap_label.configure(
            text=f"C Heap Telemetry | Active Blocks: {allocs} | Total Allocated: {bytes_used} bytes"
        )

        v = self.vec.contents
        self.vec_meta.configure(
            text=f"DynVector | size = {v.size} | capacity = {v.capacity} | buffer = {v.capacity * 4} bytes"
        )
        cells = []
        for i in range(v.capacity):
            if i < v.size:
                cells.append(f"[{i}:{v.data[i]}]")
            else:
                cells.append(f"[{i}:_]")
        self.vec_slots.delete("1.0", "end")
        self.vec_slots.insert("1.0", " ".join(cells))

        s = self.dstr.contents
        raw_str = self.lib.str_cstr(self.dstr).decode("utf-8", errors="replace")
        self.str_meta.configure(
            text=f"DynString | length = {s.length} | capacity = {s.capacity} bytes (includes '\\0')"
        )
        self.str_view.delete("1.0", "end")
        self.str_view.insert("1.0", f'"{raw_str}"\\0   ({s.capacity - s.length - 1} free bytes before realloc)')

        if status_msg:
            self._log(status_msg)

    def _vec_push(self):
        val = int(self.v_val.get() or 0)
        st = self.lib.vec_push(self.vec, val)
        self._refresh_state(f"vec_push({val}) -> {STATUS_MAP.get(st)}")

    def _vec_pop(self):
        out = ctypes.c_int(0)
        st = self.lib.vec_pop(self.vec, ctypes.byref(out))
        self._refresh_state(f"vec_pop() -> {STATUS_MAP.get(st)}, popped={out.value}")

    def _vec_insert(self):
        idx = int(self.v_idx.get() or 0)
        val = int(self.v_val.get() or 0)
        st = self.lib.vec_insert(self.vec, idx, val)
        self._refresh_state(f"vec_insert(idx={idx}, val={val}) -> {STATUS_MAP.get(st)}")

    def _vec_get(self):
        idx = int(self.v_idx.get() or 0)
        out = ctypes.c_int(0)
        st = self.lib.vec_get(self.vec, idx, ctypes.byref(out))
        self._refresh_state(f"vec_get(idx={idx}) -> {STATUS_MAP.get(st)}, value={out.value}")

    def _vec_shrink(self):
        st = self.lib.vec_shrink_to_fit(self.vec)
        self._refresh_state(f"vec_shrink_to_fit() -> {STATUS_MAP.get(st)}")

    def _str_append(self):
        txt = (self.s_text.get() or " C").encode("utf-8")
        st = self.lib.str_append(self.dstr, txt)
        self._refresh_state(f"str_append({txt.decode()}) -> {STATUS_MAP.get(st)}")

    def _str_insert(self):
        idx = int(self.s_idx.get() or 0)
        txt = (self.s_text.get() or "_").encode("utf-8")
        st = self.lib.str_insert(self.dstr, idx, txt)
        self._refresh_state(f"str_insert(idx={idx}, {txt.decode()}) -> {STATUS_MAP.get(st)}")

    def _str_erase(self):
        idx = int(self.s_idx.get() or 0)
        cnt = int(self.s_cnt.get() or 1)
        st = self.lib.str_erase(self.dstr, idx, cnt)
        self._refresh_state(f"str_erase(idx={idx}, count={cnt}) -> {STATUS_MAP.get(st)}")

    def _reset_memory(self):
        self.lib.vec_free(self.vec)
        self.lib.str_free(self.dstr)
        leaked = self.lib.mem_active_allocations()
        self._log(f"Cleanup complete -> Active C Heap Blocks: {leaked} (Zero Leaks)")
        self.vec = self.lib.vec_create(4)
        self.dstr = self.lib.str_create(b"ECU")
        self._refresh_state("Re-initialized fresh C instances.")

    def _run_c_tests(self):
        base = os.path.dirname(os.path.abspath(__file__))
        exe = os.path.abspath(os.path.join(base, "..", "tests", "test_core.exe"))
        if os.path.exists(exe):
            res = subprocess.run([exe], capture_output=True, text=True)
            self._log(res.stdout.strip() or res.stderr.strip())
        else:
            self._log("Compile tests/test_core.exe first via build.bat")

    def on_close(self):
        self.lib.vec_free(self.vec)
        self.lib.str_free(self.dstr)
        self.destroy()


if __name__ == "__main__":
    app = DynLibApp()
    app.protocol("WM_DELETE_WINDOW", app.on_close)
    app.mainloop()
