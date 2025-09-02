
# ChatBrowser

一个用于浏览和编辑AI对话数据的桌面应用程序。

## 功能特性

- 支持导入/导出JSON格式的对话数据
- 浏览多段对话和消息
- 基本的消息编辑功能
- 可扩展的转换器架构

## 安装依赖

```bash
pip install -r requirements.txt
```

## 使用说明

1. 运行 `python src/main.py` 启动程序
2. 使用文件菜单导入对话数据
3. 在左侧选择对话，右侧查看消息
4. 可以在底部添加新消息
5. 使用文件菜单导出修改后的数据

## 开发扩展

要添加新的数据格式支持，请：
1. 在 `src/models/converters.py` 中继承 `BaseConverter`
2. 在 `CONVERTERS` 字典中注册新转换器
