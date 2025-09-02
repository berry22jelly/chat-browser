import tkinter as tk
from tkinter import ttk
from typing import List
from models.converter import CONVERTERS

class ImportExportDialog(tk.Toplevel):
    def __init__(self, parent, mode: str):
        super().__init__(parent)
        self.mode = mode  # 'import' or 'export'
        self.format_var = tk.StringVar()
        self.result = None
        
        self.title(f"选择格式 - {mode.title()}")
        self.geometry("300x150")
        self.resizable(False, False)
        
        self._setup_ui()
        
    def _setup_ui(self):
        main_frame = ttk.Frame(self)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        ttk.Label(main_frame, text="选择格式:").pack(pady=(0, 10))
        
        format_combo = ttk.Combobox(main_frame, textvariable=self.format_var, 
                                   values=list(CONVERTERS.keys()), state='readonly')
        format_combo.pack(pady=(0, 20))
        format_combo.current(0)
        
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X)
        
        ttk.Button(button_frame, text="确定", command=self._on_confirm).pack(side=tk.RIGHT, padx=(5, 0))
        ttk.Button(button_frame, text="取消", command=self.destroy).pack(side=tk.RIGHT)
        
    def _on_confirm(self):
        self.result = self.format_var.get()
        self.destroy()