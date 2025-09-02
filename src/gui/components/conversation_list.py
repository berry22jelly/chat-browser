import tkinter as tk
from tkinter import ttk
from typing import List, Dict, Callable, Optional
from models.chat import Conversation

class ConversationList(ttk.Frame):
    def __init__(self, parent, on_selection_change: Optional[Callable] = None, 
                 on_conversation_click: Optional[Callable] = None):
        super().__init__(parent)
        self.on_selection_change = on_selection_change
        self.on_conversation_click = on_conversation_click  # 新增：对话点击回调
        self.checkbox_vars: Dict[int, tk.BooleanVar] = {}
        self.conversations: List[Conversation] = []
        
        self._setup_ui()
    
    def _setup_ui(self):
        style = ttk.Style()
        style.configure('Vertical.TScrollbar', troughcolor='lightgray', width=15)
        # 创建带滚动条的框架
        self.canvas = tk.Canvas(self)
        scrollbar = ttk.Scrollbar(self, orient=tk.VERTICAL, command=self.canvas.yview, style='Vertical.TScrollbar')
        self.scrollable_frame = ttk.Frame(self.canvas)
        
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        
        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side=tk.LEFT, fill=tk.Y)
        self.canvas.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        
        # 绑定鼠标滚轮事件
        self.canvas.bind("<Enter>", self._bind_mousewheel)
        self.canvas.bind("<Leave>", self._unbind_mousewheel)
        
        # 全选复选框
        self.select_all_var = tk.BooleanVar(value=False)
        select_all_checkbox = ttk.Checkbutton(
            self.scrollable_frame, 
            text="全选", 
            variable=self.select_all_var,
            command=self._on_select_all
        )
        select_all_checkbox.pack(anchor="w", padx=5, pady=(5, 10))
        
        # 分隔线
        ttk.Separator(self.scrollable_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, padx=5, pady=(0, 10))

    def set_conversations(self, conversations: List[Conversation]):
        """设置对话列表"""
        self.conversations = conversations
        self._refresh_list()
    
    def _refresh_list(self):
        """刷新对话列表显示"""
        # 清除现有内容（保留全选复选框）
        for widget in self.scrollable_frame.winfo_children()[2:]:  # 跳过前两个组件（全选和分隔线）
            widget.destroy()
        
        self.checkbox_vars.clear()
        
        # 添加对话复选框
        for i, conversation in enumerate(self.conversations):
            var = tk.BooleanVar(value=False)
            self.checkbox_vars[i] = var
            
            frame = ttk.Frame(self.scrollable_frame)
            frame.pack(fill=tk.X, padx=5, pady=2)
            
            checkbox = ttk.Checkbutton(
                frame, 
                text=conversation.title, 
                variable=var,
                command=self._on_checkbox_change
            )
            checkbox.pack(side=tk.LEFT, anchor="w")
            
            # 添加对话标题点击区域（用于选择对话显示消息）
            title_label = ttk.Label(
                frame, 
                text=conversation.title, 
                cursor="hand2",
                foreground="blue"
            )
            title_label.pack(side=tk.LEFT, anchor="w", padx=(5, 0))
            
            # 绑定点击事件
            title_label.bind("<Button-1>", lambda e, idx=i: self._on_conversation_click(idx))
            
            # 添加悬停提示显示完整标题
            self._create_tooltip(checkbox, conversation.title)
            self._create_tooltip(title_label, conversation.title)

        self.canvas.update_idletasks()
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
    
    def _create_tooltip(self, widget, text):
        """创建悬停提示"""
        tooltip = tk.Toplevel(widget)
        tooltip.wm_overrideredirect(True)
        tooltip.wm_withdraw()
        
        label = ttk.Label(tooltip, text=text, background="yellow", relief="solid", borderwidth=1)
        label.pack()
        
        def enter(event):
            x, y, _, _ = widget.bbox("insert")
            x += widget.winfo_rootx() + 25
            y += widget.winfo_rooty() + 25
            tooltip.wm_geometry(f"+{x}+{y}")
            tooltip.wm_deiconify()
        
        def leave(event):
            tooltip.wm_withdraw()
        
        widget.bind("<Enter>", enter)
        widget.bind("<Leave>", leave)
    
    def _on_checkbox_change(self):
        """复选框状态变化时的回调"""
        # 更新全选状态
        all_checked = all(var.get() for var in self.checkbox_vars.values())
        none_checked = all(not var.get() for var in self.checkbox_vars.values())
        
        # 防止递归调用
        if self.select_all_var.get() != all_checked:
            self.select_all_var.set(all_checked)
        
        if self.on_selection_change:
            selected_count = self.get_selected_count()
            self.on_selection_change(selected_count)
    
    def _on_select_all(self):
        """全选/取消全选"""
        select_all = self.select_all_var.get()
        for var in self.checkbox_vars.values():
            var.set(select_all)
        
        if self.on_selection_change:
            selected_count = len(self.checkbox_vars) if select_all else 0
            self.on_selection_change(selected_count)
    
    def _on_conversation_click(self, index: int):
        """对话标题点击事件"""
        if self.on_conversation_click:
            self.on_conversation_click(index)
    
    def get_selected_indices(self) -> List[int]:
        """获取选中的对话索引"""
        return [i for i, var in self.checkbox_vars.items() if var.get()]
    
    def get_selected_count(self) -> int:
        """获取选中的对话数量"""
        return len(self.get_selected_indices())
    
    def clear_selection(self):
        """清除所有选择"""
        self.select_all_var.set(False)
        for var in self.checkbox_vars.values():
            var.set(False)
        
        if self.on_selection_change:
            self.on_selection_change(0)
    
    def _bind_mousewheel(self, event):
        """绑定鼠标滚轮事件"""
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)
    
    def _unbind_mousewheel(self, event):
        """解绑鼠标滚轮事件"""
        self.canvas.unbind_all("<MouseWheel>")
    
    def _on_mousewheel(self, event):
        """鼠标滚轮滚动事件"""
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")