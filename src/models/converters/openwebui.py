
from typing import Dict, Any, List
from datetime import datetime
from ..chat import ChatData, Conversation, Message, Role
from ..BaseConverter import BaseConverter
import json

class OpenWebUIConverter(BaseConverter):
    def import_chat(self, file_path: str) -> ChatData:
        """
        导入OpenWebUI历史对话格式
        
        示例格式:
        [{
            "id": "会话ID",
            "title": "标题",
            "chat": {
                "history": {
                    "messages": {
                        "消息ID1": {消息详情},
                        "消息ID2": {消息详情}
                    }
                },
                "messages": [消息数组]
            }
        }]
        """
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        chat_data = ChatData()
        
        for conversation_data in data:
            # 创建对话
            conversation = Conversation(
                id=conversation_data['id'],
                title=conversation_data['title'],
                metadata={
                    'user_id': conversation_data.get('user_id'),
                    'created_at': conversation_data.get('created_at'),
                    'updated_at': conversation_data.get('updated_at'),
                    'share_id': conversation_data.get('share_id'),
                    'archived': conversation_data.get('archived'),
                    'pinned': conversation_data.get('pinned'),
                    'meta': conversation_data.get('meta', {}),
                    'folder_id': conversation_data.get('folder_id')
                }
            )
            
            chat_info = conversation_data['chat']
            
            # 处理消息 - 优先使用messages数组，如果没有则从history.messages中提取
            if 'messages' in chat_info and isinstance(chat_info['messages'], list):
                # 使用messages数组
                for msg_data in chat_info['messages']:
                    message = self._create_message_from_dict(msg_data)
                    conversation.add_message(message)
            elif 'history' in chat_info and 'messages' in chat_info['history']:
                # 从history.messages字典中提取消息
                messages_dict = chat_info['history']['messages']
                # 按时间戳排序消息
                sorted_messages = sorted(
                    messages_dict.values(), 
                    key=lambda x: x.get('timestamp', 0)
                )
                for msg_data in sorted_messages:
                    message = self._create_message_from_dict(msg_data)
                    conversation.add_message(message)
            
            chat_data.add_conversation(conversation)
        
        return chat_data
    
    def _create_message_from_dict(self, msg_data: Dict[str, Any]) -> Message:
        """从原始消息数据创建Message对象"""
        # 转换角色
        role_map = {
            'user': Role.USER,
            'assistant': Role.ASSISTANT,
            'system': Role.SYSTEM
        }
        
        role = role_map.get(msg_data.get('role', 'user'), Role.USER)
        
        # 转换时间戳 (可能是秒或毫秒时间戳)
        timestamp = msg_data.get('timestamp')
        if timestamp:
            # 判断是秒还是毫秒时间戳
            if timestamp > 1e12:  # 毫秒时间戳
                timestamp = datetime.fromtimestamp(timestamp / 1000)
            else:  # 秒时间戳
                timestamp = datetime.fromtimestamp(timestamp)
        else:
            timestamp = datetime.now()
        
        # 准备元数据
        metadata = {
            'id': msg_data.get('id'),
            'parent_id': msg_data.get('parentId'),
            'children_ids': msg_data.get('childrenIds', []),
            'model': msg_data.get('model'),
            'model_name': msg_data.get('modelName'),
            'model_idx': msg_data.get('modelIdx'),
            'models': msg_data.get('models', []),
            'usage': msg_data.get('usage', {}),
            'done': msg_data.get('done', False)
        }
        
        # 清理空值
        metadata = {k: v for k, v in metadata.items() if v is not None}
        
        return Message(
            role=role,
            content=msg_data.get('content', ''),
            timestamp=timestamp,
            metadata=metadata
        )
    
    def export_chat(self, chat_data: ChatData, file_path: str):
        """导出功能暂不实现"""
        raise NotImplementedError("Export for OpenWebUI history format is not implemented yet")
