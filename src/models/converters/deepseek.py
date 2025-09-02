from typing import Dict, Any, List
from datetime import datetime
from ..chat import ChatData, Conversation, Message, Role
from ..BaseConverter import BaseConverter
import json

class DeepseekConverter(BaseConverter):
    def import_chat(self, file_path: str) -> ChatData:
        """
        导入自定义树形结构的对话数据
        
        数据结构说明：
        - 每个对话是一个字典，包含id、title、mapping等字段
        - mapping中包含所有消息节点，以id为键
        - 每个消息节点包含parent、children、message等信息
        - message中包含fragments数组，每个fragment有type和content
        """
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        chat_data = ChatData()
        
        # 处理每个对话
        for conversation_data in data:
            conversation = self._convert_conversation(conversation_data)
            chat_data.add_conversation(conversation)
        
        return chat_data
    
    def _convert_conversation(self, conv_data: Dict[str, Any]) -> Conversation:
        """将单个对话数据转换为Conversation对象"""
        conversation = Conversation(
            id=conv_data['id'],
            title=conv_data['title'],
            metadata={
                'inserted_at': conv_data.get('inserted_at'),
                'updated_at': conv_data.get('updated_at')
            }
        )
        
        # 构建消息树并提取对话序列
        messages = self._extract_messages_from_tree(conv_data['mapping'])
        for message in messages:
            conversation.add_message(message)
        
        return conversation
    
    def _extract_messages_from_tree(self, mapping: Dict[str, Any]) -> List[Message]:
        """
        从树形结构中提取线性对话序列
        
        策略：
        1. 找到根节点 (parent为null)
        2. 深度优先遍历树结构，提取所有非空的message节点
        3. 根据fragments中的type确定角色
        """
        messages = []
        
        # 找到根节点
        root_node = None
        for node_id, node_data in mapping.items():
            if node_data['parent'] is None:  # 根节点
                root_node = node_data
                break
        
        if not root_node:
            return messages
        
        # 深度优先遍历
        def dfs_traverse(node_id: str):
            node = mapping[node_id]
            
            # 处理当前节点的消息（如果有）
            if node['message'] is not None:
                message = self._convert_message_node(node)
                if message:
                    messages.append(message)
            
            # 递归处理所有子节点
            for child_id in node.get('children', []):
                if child_id in mapping:
                    dfs_traverse(child_id)
        
        # 从根节点的第一个子节点开始遍历
        for child_id in root_node.get('children', []):
            if child_id in mapping:
                dfs_traverse(child_id)
        
        return messages
    
    def _convert_message_node(self, node: Dict[str, Any]) -> Message:
        """将消息节点转换为Message对象"""
        message_data = node['message']
        
        # 确定角色
        role = self._determine_role(message_data['fragments'])
        
        # 合并所有片段内容
        content = self._combine_fragments(message_data['fragments'])
        
        # 转换时间戳
        timestamp = self._parse_timestamp(message_data['inserted_at'])
        
        # 创建消息对象
        return Message(
            role=role,
            content=content,
            timestamp=timestamp,
            metadata={
                'node_id': node['id'],
                'parent_id': node['parent'],
                'children_ids': node.get('children', []),
                'model': message_data.get('model'),
                'files': message_data.get('files', [])
            }
        )
    
    def _determine_role(self, fragments: List[Dict[str, Any]]) -> Role:
        """根据fragments类型确定消息角色"""
        if not fragments:
            return Role.USER  # 默认角色
        
        fragment_type = fragments[0]['type']
        
        if fragment_type == 'REQUEST':
            return Role.USER
        elif fragment_type == 'RESPONSE':
            return Role.ASSISTANT
        else:
            # 未知类型，尝试根据内容推断
            return Role.USER
    
    def _combine_fragments(self, fragments: List[Dict[str, Any]]) -> str:
        """合并所有片段的内容"""
        return '\n'.join(fragment['content'] for fragment in fragments)
    
    def _parse_timestamp(self, timestamp_str: str) -> datetime:
        """解析时间戳字符串"""
        try:
            # 尝试解析带时区的时间戳
            if '+' in timestamp_str or '-' in timestamp_str:
                return datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
            else:
                # 如果没有时区信息，假设为UTC
                return datetime.fromisoformat(timestamp_str)
        except (ValueError, TypeError):
            # 如果解析失败，使用当前时间
            return datetime.now()
    
    def export_chat(self, chat_data: ChatData, file_path: str):
        """导出功能暂不实现"""
        raise NotImplementedError("Export functionality not implemented for CustomTreeConverter")
