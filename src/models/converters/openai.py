from typing import Dict, Any, List
from datetime import datetime
from ..chat import ChatData, Conversation, Message, Role
from ..BaseConverter import BaseConverter
import json


class OpenAIConverter(BaseConverter):
    """处理OpenAI导出数据映射结构的转换器"""
    
    def import_chat(self, file_path: str) -> ChatData:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        chat_data = ChatData()
        
        for conversation_data in data:
            conversation = self._convert_conversation(conversation_data)
            chat_data.add_conversation(conversation)
        
        return chat_data
    
    def _convert_conversation(self, conv_data: Dict[str, Any]) -> Conversation:
        """转换单个对话"""
        conversation = Conversation(
            id=conv_data.get('id', ''),
            title=conv_data.get('title', 'Untitled'),
            metadata={
                'create_time': conv_data.get('create_time'),
                'update_time': conv_data.get('update_time'),
                'conversation_id': conv_data.get('conversation_id'),
                'current_node': conv_data.get('current_node')
            }
        )
        
        # 构建消息树并提取线性消息序列
        messages = self._build_message_sequence(conv_data['mapping'])
        for msg_data in messages:
            message = self._convert_message(msg_data)
            conversation.add_message(message)
        
        return conversation
    
    def _build_message_sequence(self, mapping: Dict[str, Any]) -> List[Dict[str, Any]]:
        """从树形映射构建线性消息序列"""
        # 找到根节点（通常为client-created-root）
        root_id = None
        for node_id, node in mapping.items():
            if node.get('parent') is None and 'client-created-root' in node_id:
                root_id = node_id
                break
        
        if not root_id:
            # 如果没有找到标准根节点，尝试找到任何没有父节点的节点
            for node_id, node in mapping.items():
                if node.get('parent') is None:
                    root_id = node_id
                    break
        
        if not root_id:
            # 如果仍然没有找到，返回空列表
            return []
        
        # 使用深度优先搜索构建消息序列
        messages = []
        self._dfs_traverse(mapping, root_id, messages)
        
        # 过滤掉没有消息内容的节点（如系统占位节点）
        return [msg for msg in messages if msg.get('message') and msg['message'].get('content')]
    
    def _dfs_traverse(self, mapping: Dict[str, Any], current_id: str, messages: List[Dict[str, Any]]):
        """深度优先遍历消息树"""
        current_node = mapping.get(current_id)
        if not current_node:
            return
        
        # 添加当前节点（如果有消息内容）
        if current_node.get('message'):
            messages.append(current_node)
        
        # 递归遍历子节点
        for child_id in current_node.get('children', []):
            self._dfs_traverse(mapping, child_id, messages)
    
    def _convert_message(self, msg_data: Dict[str, Any]) -> Message:
        """转换单个消息"""
        message_info = msg_data['message']
        
        # 确定角色
        role_str = message_info['author']['role']
        if role_str == 'system':
            role = Role.SYSTEM
        elif role_str == 'user':
            role = Role.USER
        elif role_str == 'assistant':
            role = Role.ASSISTANT
        else:
            role = Role.SYSTEM  # 默认为系统角色
        
        # 提取消息内容
        content = self._extract_content(message_info['content'])
        
        # 转换时间戳
        create_time = message_info.get('create_time')
        if create_time:
            timestamp = datetime.fromtimestamp(create_time)
        else:
            timestamp = datetime.now()
        
        # 构建元数据
        metadata = {
            'id': message_info.get('id'),
            'status': message_info.get('status'),
            'end_turn': message_info.get('end_turn'),
            'weight': message_info.get('weight'),
            'recipient': message_info.get('recipient'),
            'channel': message_info.get('channel'),
            'message_metadata': message_info.get('metadata', {})
        }
        
        return Message(
            role=role,
            content=content,
            timestamp=timestamp,
            metadata=metadata
        )
    
    def _extract_content(self, content_data: Dict[str, Any]) -> str:
        """从内容数据中提取文本内容"""
        content_type = content_data.get('content_type', 'text')
        
        if content_type == 'text' and 'parts' in content_data:
            # 文本内容，可能有多个部分
            parts = content_data['parts']
            if parts and isinstance(parts, list):
                return '\n'.join(str(part) for part in parts if part)
        
        elif content_type == 'thoughts' and 'thoughts' in content_data:
            # 思考内容，提取思考摘要
            thoughts = content_data['thoughts']
            if thoughts and isinstance(thoughts, list):
                thought_texts = []
                for thought in thoughts:
                    if 'summary' in thought:
                        thought_texts.append(f"思考: {thought['summary']}")
                    if 'content' in thought:
                        thought_texts.append(f"内容: {thought['content']}")
                return '\n'.join(thought_texts)
        
        elif content_type == 'code' and 'text' in content_data:
            # 代码内容
            return f"代码:\n{content_data['text']}"
        
        elif content_type == 'reasoning_recap' and 'content' in content_data:
            # 推理摘要
            return f"推理摘要: {content_data['content']}"
        
        # 其他类型的内容或无法解析的内容
        return f"[{content_type} 类型内容]"
    
    def export_chat(self, chat_data: ChatData, file_path: str):
        # 导出功能暂不实现
        raise NotImplementedError("Export for MappingTree format is not implemented yet")
