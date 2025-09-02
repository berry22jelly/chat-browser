from abc import ABC, abstractmethod
from typing import Dict, Any
from .chat import ChatData
import json
from.BaseConverter import BaseConverter

class JSONConverter(BaseConverter):
    def import_chat(self, file_path: str) -> ChatData:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return ChatData.from_dict(data)
    
    def export_chat(self, chat_data: ChatData, file_path: str):
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(chat_data.to_dict(), f, ensure_ascii=False, indent=2)


from .converters.deepseek import DeepseekConverter
from .converters.openai import OpenAIConverter
from .converters.openwebui import OpenWebUIConverter

# 注册所有转换器
CONVERTERS = {
    'json': JSONConverter(),
    'openai': OpenAIConverter(),
    'deepseek': DeepseekConverter(),
    'openwebui': OpenWebUIConverter(),
}

def get_converter(format_name: str) -> BaseConverter:
    if format_name not in CONVERTERS:
        raise ValueError(f"Unsupported format: {format_name}")
    return CONVERTERS[format_name]