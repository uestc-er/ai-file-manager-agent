# AI File Manager Agent

一个基于AI的智能文件管理系统，使用DeepSeek API提供自然语言交互的文件操作能力。

## 项目简介

AI File Manager Agent 是一个智能文件管理助手，允许用户通过自然语言命令来执行文件系统操作。项目基于 `pydantic-ai` 框架构建，集成了DeepSeek大语言模型，提供安全、直观的文件管理体验。

## 主要功能

### 🗂️ 文件系统操作
- **目录导航**: 查看和切换当前工作目录
- **文件浏览**: 列出目录内容
- **文件读写**: 读取和写入文件内容
- **文件管理**: 创建、删除、移动文件和目录

### 🔒 安全特性
- **路径黑名单**: 保护系统关键目录
- **操作确认**: 危险操作前要求用户确认
- **权限检查**: 防止访问受限路径

### 🤖 AI交互
- **自然语言理解**: 使用DeepSeek模型解析用户意图
- **智能工具选择**: 自动选择合适的文件操作工具
- **对话式交互**: 支持普通对话和文件操作混合使用

## 技术栈

- **Python 3.8+**
- **pydantic-ai**: AI代理框架
- **DeepSeek API**: 大语言模型服务
- **python-dotenv**: 环境变量管理
- **pathlib**: 跨平台路径处理

## 安装和运行

### 前置要求
- Python 3.8 或更高版本
- DeepSeek API密钥

### 安装步骤

1. **克隆项目**
   ```bash
   git clone https://github.com/your-username/ai-file-manager-agent.git
   cd ai-file-manager-agent
   ```

2. **安装依赖**
   ```bash
   pip install -r requirements.txt
   ```

3. **配置环境变量**
   - 复制 `.env.example` 为 `.env`
   - 在 `.env` 文件中设置你的DeepSeek API密钥：
     ```
     DEEPSEEK_API_KEY=your_deepseek_api_key_here
     ```

4. **运行应用**
   ```bash
   python main.py
   ```

### 使用示例

启动后，你可以使用自然语言命令来管理文件：

```
Input: 列出当前目录的内容
Output: ['file1.txt', 'folder1', 'main.py']

Input: 读取 main.py 文件
Output: [文件内容...]

Input: 创建一个名为 test.txt 的文件，内容为 "Hello World"
Output: [CONFIRMATION_REQUIRED] File 'test.txt' already exists. Are you sure you want to overwrite it?
> Proceed? (y/n): y
Output: File 'test.txt' written successfully.
```

## 项目结构

```
ai-file-manager-agent/
├── main.py              # 主程序入口，AI代理初始化
├── tool_agent.py        # 文件操作工具函数
├── requirements.txt     # Python依赖包列表
├── .env.example        # 环境变量模板
├── .gitignore          # Git忽略文件配置
└── README.md           # 项目说明文档
```

## 安全说明

- 项目内置了系统关键目录的黑名单保护
- 所有危险操作（删除、覆盖等）都需要用户确认
- 建议在非生产环境中使用

## 贡献指南

欢迎提交Issue和Pull Request来改进项目！

## 许可证

MIT License

## 联系方式

如有问题，请通过GitHub Issues联系我们。
