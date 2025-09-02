from abc import ABC, abstractmethod
from typing import Dict, Any
from .chat import ChatData
import json

class BaseConverter(ABC):
    @abstractmethod
    def import_chat(self, file_path: str) -> ChatData:
        pass
    
    @abstractmethod
    def export_chat(self, chat_data: ChatData, file_path: str):
        pass