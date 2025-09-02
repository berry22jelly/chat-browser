from dataclasses import dataclass, field
from typing import List, Dict, Any
from enum import Enum
import json
from datetime import datetime

class Role(Enum):
    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"

@dataclass
class Message:
    role: Role
    content: str
    timestamp: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "role": self.role.value,
            "content": self.content,
            "timestamp": self.timestamp.isoformat(),
            "metadata": self.metadata
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Message':
        return cls(
            role=Role(data['role']),
            content=data['content'],
            timestamp=datetime.fromisoformat(data['timestamp']),
            metadata=data.get('metadata', {})
        )

@dataclass
class Conversation:
    id: str
    title: str
    messages: List[Message] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def add_message(self, message: Message):
        self.messages.append(message)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "title": self.title,
            "messages": [msg.to_dict() for msg in self.messages],
            "metadata": self.metadata
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Conversation':
        conversation = cls(
            id=data['id'],
            title=data['title'],
            metadata=data.get('metadata', {})
        )
        conversation.messages = [
            Message.from_dict(msg_data) for msg_data in data['messages']
        ]
        return conversation

@dataclass
class ChatData:
    conversations: List[Conversation] = field(default_factory=list)
    version: str = "1.0"
    metadata: Dict[str, Any] = field(default_factory=dict)

    def add_conversation(self, conversation: Conversation):
        self.conversations.append(conversation)

    def remove_conversation(self, conversation_id: str) -> bool:
        """删除指定ID的对话，返回是否成功删除"""
        initial_length = len(self.conversations)
        self.conversations = [
            conv for conv in self.conversations if conv.id != conversation_id
        ]
        return len(self.conversations) < initial_length

    def remove_conversation_by_index(self, index: int) -> bool:
        """根据索引删除对话，返回是否成功删除"""
        if 0 <= index < len(self.conversations):
            del self.conversations[index]
            return True
        return False

    def remove_conversations_by_indices(self, indices: List[int]) -> int:
        """批量删除多个索引的对话，返回成功删除的数量"""
        # 按降序排序索引，避免删除时索引变化
        indices.sort(reverse=True)
        count = 0
        for index in indices:
            if 0 <= index < len(self.conversations):
                del self.conversations[index]
                count += 1
        return count

    def remove_conversations_by_ids(self, conversation_ids: List[str]) -> int:
        """批量删除多个ID的对话，返回成功删除的数量"""
        initial_count = len(self.conversations)
        self.conversations = [
            conv for conv in self.conversations if conv.id not in conversation_ids
        ]
        return initial_count - len(self.conversations)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "version": self.version,
            "conversations": [conv.to_dict() for conv in self.conversations],
            "metadata": self.metadata
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ChatData':
        chat_data = cls(
            version=data.get('version', '1.0'),
            metadata=data.get('metadata', {})
        )
        chat_data.conversations = [
            Conversation.from_dict(conv_data) for conv_data in data['conversations']
        ]
        return chat_data