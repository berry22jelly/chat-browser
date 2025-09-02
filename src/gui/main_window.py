import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from typing import Optional
from models.chat import ChatData, Conversation, Message, Role
from models.converter import get_converter, CONVERTERS
from gui.components.conversation_list import ConversationList
from gui.import_export_dialog import ImportExportDialog

class MainWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("ChatBrowser")
        self.geometry("1400x800")
        
        self.chat_data: Optional[ChatData] = None
        self.current_conversation: Optional[Conversation] = None
        self.selected_message_index: Optional[int] = None  # 新增：当前选中的消息索引
        
        self._setup_ui()
        self._setup_menu()
        
    def _setup_ui(self):
        # 主布局
        main_frame = ttk.Frame(self)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 左侧对话列表区域
        left_frame = ttk.Frame(main_frame, width=300)
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        left_frame.pack_propagate(False)
        
        # 操作按钮区域
        button_frame = ttk.Frame(left_frame)
        button_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(button_frame, text="对话管理", font=("Arial", 10, "bold")).pack(anchor="w")
        
        # 操作按钮
        btn_frame = ttk.Frame(button_frame)
        btn_frame.pack(fill=tk.X, pady=(5, 0))
        
        self.delete_btn = ttk.Button(btn_frame, text="删除选中", command=self._on_delete_selected, state=tk.DISABLED)
        self.delete_btn.pack(side=tk.LEFT, padx=(0, 5))
        
        self.select_all_btn = ttk.Button(btn_frame, text="全选", command=self._on_select_all)
        self.select_all_btn.pack(side=tk.LEFT, padx=(0, 5))
        
        self.clear_selection_btn = ttk.Button(btn_frame, text="清空选择", command=self._on_clear_selection)
        self.clear_selection_btn.pack(side=tk.LEFT)
        
        # 选中计数标签
        self.selection_count_label = ttk.Label(button_frame, text="已选: 0个对话")
        self.selection_count_label.pack(anchor="w", pady=(5, 0))
        
        # 对话列表（带复选框）
        self.conversation_list = ConversationList(
            left_frame, 
            on_selection_change=self._on_selection_change,
            on_conversation_click=self._on_conversation_click
        )
        self.conversation_list.pack(fill=tk.BOTH, expand=True)
        
        # 右侧消息区域
        right_frame = ttk.Frame(main_frame)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # 当前对话标题
        self.current_title_label = ttk.Label(right_frame, text="未选择对话", font=("Arial", 12, "bold"))
        self.current_title_label.pack(anchor="w", pady=(0, 10))
        
        # 消息操作按钮区域
        message_buttons_frame = ttk.Frame(right_frame)
        message_buttons_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.edit_message_btn = ttk.Button(message_buttons_frame, text="编辑消息", command=self._on_edit_message, state=tk.DISABLED)
        self.edit_message_btn.pack(side=tk.LEFT, padx=(0, 5))
        
        self.delete_message_btn = ttk.Button(message_buttons_frame, text="删除消息", command=self._on_delete_message, state=tk.DISABLED)
        self.delete_message_btn.pack(side=tk.LEFT, padx=(0, 5))
        
        self.move_up_btn = ttk.Button(message_buttons_frame, text="上移", command=self._on_move_message_up, state=tk.DISABLED)
        self.move_up_btn.pack(side=tk.LEFT, padx=(0, 5))
        
        self.move_down_btn = ttk.Button(message_buttons_frame, text="下移", command=self._on_move_message_down, state=tk.DISABLED)
        self.move_down_btn.pack(side=tk.LEFT)
        
        # 消息显示区域
        message_frame = ttk.Frame(right_frame)
        message_frame.pack(fill=tk.BOTH, expand=True)
        
        # 使用Listbox来显示消息，支持选择
        self.message_listbox = tk.Listbox(message_frame, font=("Arial", 10), selectmode=tk.SINGLE)
        scrollbar = ttk.Scrollbar(message_frame, orient=tk.VERTICAL, command=self.message_listbox.yview)
        self.message_listbox.configure(yscrollcommand=scrollbar.set)
        
        self.message_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 绑定选择事件
        self.message_listbox.bind('<<ListboxSelect>>', self._on_message_select)
        
        # 底部编辑区域
        edit_frame = ttk.Frame(right_frame)
        edit_frame.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Label(edit_frame, text="角色:").grid(row=0, column=0, padx=(0, 5))
        self.role_var = tk.StringVar(value=Role.USER.value)
        role_combo = ttk.Combobox(edit_frame, textvariable=self.role_var, 
                                 values=[role.value for role in Role], state='readonly', width=10)
        role_combo.grid(row=0, column=1, padx=(0, 10))
        
        ttk.Label(edit_frame, text="消息:").grid(row=0, column=2, padx=(0, 5))
        self.message_entry = ttk.Entry(edit_frame)
        self.message_entry.grid(row=0, column=3, sticky=tk.EW, padx=(0, 10))
        self.message_entry.bind('<Return>', self._on_add_message)
        
        ttk.Button(edit_frame, text="添加", command=self._on_add_message).grid(row=0, column=4)
        
        edit_frame.columnconfigure(3, weight=1)
        
    def _setup_menu(self):
        menubar = tk.Menu(self)
        
        # 文件菜单
        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="导入", command=self._on_import)
        file_menu.add_command(label="导出", command=self._on_export)
        file_menu.add_separator()
        file_menu.add_command(label="退出", command=self.quit)
        menubar.add_cascade(label="文件", menu=file_menu)
        
        # 编辑菜单
        edit_menu = tk.Menu(menubar, tearoff=0)
        edit_menu.add_command(label="删除选中对话", command=self._on_delete_selected)
        edit_menu.add_command(label="全选对话", command=self._on_select_all)
        edit_menu.add_command(label="清空选择", command=self._on_clear_selection)
        edit_menu.add_separator()
        edit_menu.add_command(label="清空所有对话", command=self._on_clear_all_conversations)
        menubar.add_cascade(label="编辑", menu=edit_menu)
        
        self.config(menu=menubar)
    
    def _on_selection_change(self, selected_count: int):
        """选中对话数量变化时的回调"""
        self.selection_count_label.config(text=f"已选: {selected_count}个对话")
        self.delete_btn.config(state=tk.NORMAL if selected_count > 0 else tk.DISABLED)
    
    def _on_conversation_click(self, index: int):
        """对话点击回调"""
        if self.chat_data and 0 <= index < len(self.chat_data.conversations):
            self.current_conversation = self.chat_data.conversations[index]
            self.selected_message_index = None
            self._update_message_buttons_state()
            self._display_messages()
    
    def _on_message_select(self, event):
        """消息选择回调"""
        selection = self.message_listbox.curselection()
        if selection:
            self.selected_message_index = selection[0]
            self._update_message_buttons_state()
        else:
            self.selected_message_index = None
            self._update_message_buttons_state()
    
    def _update_message_buttons_state(self):
        """更新消息操作按钮状态"""
        has_selected_message = self.selected_message_index is not None
        has_conversation = self.current_conversation is not None
        
        state_normal = tk.NORMAL if has_selected_message and has_conversation else tk.DISABLED
        state_move_up = tk.NORMAL if has_selected_message and has_conversation and self.selected_message_index > 0 else tk.DISABLED
        state_move_down = tk.NORMAL if (has_selected_message and has_conversation and 
                                      self.selected_message_index < len(self.current_conversation.messages) - 1) else tk.DISABLED
        
        self.edit_message_btn.config(state=state_normal)
        self.delete_message_btn.config(state=state_normal)
        self.move_up_btn.config(state=state_move_up)
        self.move_down_btn.config(state=state_move_down)
    
    def _on_edit_message(self):
        """编辑选中的消息"""
        if self.selected_message_index is None or not self.current_conversation:
            return
        
        message = self.current_conversation.messages[self.selected_message_index]
        
        # 创建编辑对话框
        dialog = MessageEditDialog(self, message)
        self.wait_window(dialog)
        
        if dialog.result:
            edited_message = dialog.result
            self.current_conversation.messages[self.selected_message_index] = edited_message
            self._display_messages()
            # 重新选择刚才编辑的消息
            self.message_listbox.selection_set(self.selected_message_index)
    
    def _on_delete_message(self):
        """删除选中的消息"""
        if self.selected_message_index is None or not self.current_conversation:
            return
        
        message = self.current_conversation.messages[self.selected_message_index]
        role_display = {
            Role.SYSTEM: "系统",
            Role.USER: "用户",
            Role.ASSISTANT: "助手"
        }.get(message.role, message.role.value)
        
        # 确认删除
        result = messagebox.askyesno(
            "确认删除", 
            f"确定要删除这条消息吗？\n\n{role_display}: {message.content[:100]}{'...' if len(message.content) > 100 else ''}"
        )
        
        if result:
            del self.current_conversation.messages[self.selected_message_index]
            self.selected_message_index = None
            self._display_messages()
            self._update_message_buttons_state()
    
    def _on_move_message_up(self):
        """上移选中的消息"""
        if (self.selected_message_index is None or not self.current_conversation or 
            self.selected_message_index <= 0):
            return
        
        # 交换消息位置
        messages = self.current_conversation.messages
        messages[self.selected_message_index], messages[self.selected_message_index - 1] = (
            messages[self.selected_message_index - 1], messages[self.selected_message_index]
        )
        self.selected_message_index -= 1
        self._display_messages()
        self.message_listbox.selection_set(self.selected_message_index)
        self._update_message_buttons_state()
    
    def _on_move_message_down(self):
        """下移选中的消息"""
        if (self.selected_message_index is None or not self.current_conversation or 
            self.selected_message_index >= len(self.current_conversation.messages) - 1):
            return
        
        # 交换消息位置
        messages = self.current_conversation.messages
        messages[self.selected_message_index], messages[self.selected_message_index + 1] = (
            messages[self.selected_message_index + 1], messages[self.selected_message_index]
        )
        self.selected_message_index += 1
        self._display_messages()
        self.message_listbox.selection_set(self.selected_message_index)
        self._update_message_buttons_state()
    
    def _on_select_all(self):
        """全选所有对话"""
        if self.conversation_list:
            self.conversation_list.select_all_var.set(True)
            self.conversation_list._on_select_all()
    
    def _on_clear_selection(self):
        """清空所有选择"""
        if self.conversation_list:
            self.conversation_list.clear_selection()
    
    def _on_import(self):
        # 先弹出格式选择对话框
        dialog = ImportExportDialog(self, 'import')
        self.wait_window(dialog)
        
        if not dialog.result:
            return
            
        format_name = dialog.result
        file_path = filedialog.askopenfilename(
            filetypes=[(f"{format_name.upper()} files", f"*.{format_name}"), ("All files", "*.*")]
        )
        
        if file_path:
            try:
                converter = get_converter(format_name)
                self.chat_data = converter.import_chat(file_path)
                self._refresh_conversation_list()
                messagebox.showinfo("成功", f"成功导入 {len(self.chat_data.conversations)} 个对话")
            except Exception as e:
                messagebox.showerror("错误", f"导入失败: {str(e)}")
    
    def _on_export(self):
        if not self.chat_data or not self.chat_data.conversations:
            messagebox.showwarning("警告", "没有数据可导出")
            return
        
        # 先弹出格式选择对话框
        dialog = ImportExportDialog(self, 'export')
        self.wait_window(dialog)
        
        if not dialog.result:
            return
            
        format_name = dialog.result
        file_path = filedialog.asksaveasfilename(
            defaultextension=f".{format_name}",
            filetypes=[(f"{format_name.upper()} files", f"*.{format_name}"), ("All files", "*.*")]
        )
        
        if file_path:
            try:
                converter = get_converter(format_name)
                converter.export_chat(self.chat_data, file_path)
                messagebox.showinfo("成功", "导出成功")
            except Exception as e:
                messagebox.showerror("错误", f"导出失败: {str(e)}")
    
    def _refresh_conversation_list(self):
        """刷新对话列表显示"""
        if self.chat_data:
            self.conversation_list.set_conversations(self.chat_data.conversations)
        else:
            self.conversation_list.set_conversations([])
        
        self.current_conversation = None
        self.selected_message_index = None
        self._display_messages()
        self._update_message_buttons_state()
        self._on_selection_change(0)
    
    def _display_messages(self):
        """显示当前对话的消息"""
        self.message_listbox.delete(0, tk.END)
        
        if self.current_conversation:
            self.current_title_label.config(text=f"当前对话: {self.current_conversation.title}")
            for i, message in enumerate(self.current_conversation.messages):
                role_display = {
                    Role.SYSTEM: "系统",
                    Role.USER: "用户",
                    Role.ASSISTANT: "助手"
                }.get(message.role, message.role.value)
                
                # 显示消息索引和内容预览
                preview = message.content.replace('\n', ' ')[:100]
                if len(message.content) > 100:
                    preview += "..."
                
                self.message_listbox.insert(tk.END, f"{i+1}. {role_display}: {preview}")
        else:
            self.current_title_label.config(text="未选择对话")
            self.message_listbox.insert(tk.END, "请选择一个对话来查看消息")
        
        # 如果有选中的消息，重新选择
        if self.selected_message_index is not None and self.current_conversation:
            if 0 <= self.selected_message_index < len(self.current_conversation.messages):
                self.message_listbox.selection_set(self.selected_message_index)
    
    def _on_add_message(self, event=None):
        if not self.current_conversation:
            messagebox.showwarning("警告", "请先选择一个对话")
            return
            
        content = self.message_entry.get().strip()
        if not content:
            return
            
        try:
            role = Role(self.role_var.get())
            message = Message(role=role, content=content)
            self.current_conversation.add_message(message)
            
            self._display_messages()
            self.message_entry.delete(0, tk.END)
            # 自动选择新添加的消息
            self.selected_message_index = len(self.current_conversation.messages) - 1
            self.message_listbox.selection_set(self.selected_message_index)
            self._update_message_buttons_state()
        except ValueError:
            messagebox.showerror("错误", "无效的角色")
    
    def _on_delete_selected(self):
        """删除选中的对话"""
        if not self.chat_data or not self.chat_data.conversations:
            messagebox.showwarning("警告", "没有对话可删除")
            return
        
        selected_indices = self.conversation_list.get_selected_indices()
        if not selected_indices:
            messagebox.showwarning("警告", "请先选择要删除的对话")
            return
        
        # 获取选中的对话标题
        selected_titles = [self.chat_data.conversations[i].title for i in selected_indices]
        titles_preview = "\n".join(selected_titles[:3])  # 显示前3个标题
        if len(selected_titles) > 3:
            titles_preview += f"\n...等共 {len(selected_indices)} 个对话"
        
        # 确认删除
        result = messagebox.askyesno(
            "确认删除", 
            f"确定要删除以下对话吗？此操作不可恢复！\n\n{titles_preview}"
        )
        
        if result:
            deleted_count = self.chat_data.remove_conversations_by_indices(selected_indices)
            self._refresh_conversation_list()
            messagebox.showinfo("成功", f"已成功删除 {deleted_count} 个对话")
    
    def _on_clear_all_conversations(self):
        if not self.chat_data or not self.chat_data.conversations:
            messagebox.showwarning("警告", "没有对话可清空")
            return
        
        # 确认清空
        result = messagebox.askyesno("确认清空", "确定要清空所有对话吗？此操作不可恢复！")
        if result:
            self.chat_data.conversations.clear()
            self._refresh_conversation_list()
            messagebox.showinfo("成功", "所有对话已清空")


class MessageEditDialog(tk.Toplevel):
    """消息编辑对话框"""
    def __init__(self, parent, message: Message):
        super().__init__(parent)
        self.message = message
        self.result = None
        
        self.title("编辑消息")
        self.geometry("500x300")
        self.resizable(True, True)
        
        self._setup_ui()
        
    def _setup_ui(self):
        main_frame = ttk.Frame(self)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # 角色选择
        ttk.Label(main_frame, text="角色:").grid(row=0, column=0, sticky=tk.W, pady=(0, 10))
        self.role_var = tk.StringVar(value=self.message.role.value)
        role_combo = ttk.Combobox(main_frame, textvariable=self.role_var, 
                                 values=[role.value for role in Role], state='readonly', width=15)
        role_combo.grid(row=0, column=1, sticky=tk.W, pady=(0, 10), padx=(5, 0))
        
        # 消息内容
        ttk.Label(main_frame, text="消息内容:").grid(row=1, column=0, sticky=tk.NW, pady=(0, 5))
        self.content_text = tk.Text(main_frame, wrap=tk.WORD, height=10, width=50)
        content_scrollbar = ttk.Scrollbar(main_frame, orient=tk.VERTICAL, command=self.content_text.yview)
        self.content_text.configure(yscrollcommand=content_scrollbar.set)
        
        self.content_text.insert(tk.END, self.message.content)
        
        self.content_text.grid(row=2, column=0, columnspan=2, sticky=tk.NSEW, pady=(0, 10))
        content_scrollbar.grid(row=2, column=2, sticky=tk.NS, pady=(0, 10))
        
        # 按钮区域
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=3, column=0, columnspan=3, sticky=tk.EW)
        
        ttk.Button(button_frame, text="确定", command=self._on_confirm).pack(side=tk.RIGHT, padx=(5, 0))
        ttk.Button(button_frame, text="取消", command=self.destroy).pack(side=tk.RIGHT)
        
        # 配置网格权重
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(2, weight=1)
        button_frame.columnconfigure(0, weight=1)
        
    def _on_confirm(self):
        """确认编辑"""
        try:
            role = Role(self.role_var.get())
            content = self.content_text.get(1.0, tk.END).strip()
            
            if not content:
                messagebox.showwarning("警告", "消息内容不能为空")
                return
            
            # 创建新的消息对象，保留原时间戳和元数据
            edited_message = Message(
                role=role,
                content=content,
                timestamp=self.message.timestamp,
                metadata=self.message.metadata.copy()
            )
            
            self.result = edited_message
            self.destroy()
        except ValueError:
            messagebox.showerror("错误", "无效的角色")