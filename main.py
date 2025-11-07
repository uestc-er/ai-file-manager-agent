### main.py
"""
AI File Manager Agent - 主程序入口

这个模块初始化AI代理并处理用户交互循环。
使用DeepSeek大语言模型提供自然语言文件管理能力。

主要功能：
- 初始化AI代理和工具
- 处理用户输入和AI响应
- 管理操作确认流程
- 维护对话历史

作者: AI Assistant
版本: 1.0.0
"""

from pydantic_ai import Agent
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.deepseek import DeepSeekProvider
# 1. 核心修正：从顶层 `pydantic_ai` 包导入正确的 `ToolOutput` 类
from pydantic_ai import ToolOutput
from dotenv import load_dotenv
import tool_agent
import os
import asyncio

# 加载环境变量
load_dotenv()

# 获取DeepSeek API密钥
api_key = os.environ.get('DEEPSEEK_API_KEY')

# 初始化DeepSeek模型
model = OpenAIChatModel(
    'deepseek-chat',
    provider=DeepSeekProvider(api_key=api_key),
)

# 系统提示词 - 定义AI代理的行为规则
SYSTEM_PROMPT = """You are a helpful AI file system assistant. You must choose one of your tools to answer every user request.
- For conversations, use the `answer_user` tool.
- For file operations, use the appropriate tool.
- For dangerous operations (delete, write, move), first call the tool with `confirm=False`.
Your primary job is to execute tools and return their direct output.
"""

# 初始化AI代理，配置工具和系统提示
agent = Agent(model,
              system_prompt=SYSTEM_PROMPT,
              tools=[
                  tool_agent.answer_user,           # 对话工具
                  tool_agent.get_current_directory, # 获取当前目录
                  tool_agent.change_directory,      # 切换目录
                  tool_agent.list_directory_contents, # 列出目录内容
                  tool_agent.read_file,             # 读取文件
                  tool_agent.write_file,            # 写入文件
                  tool_agent.delete_file,           # 删除文件
                  tool_agent.create_directory,      # 创建目录
                  tool_agent.delete_directory,      # 删除目录
                  tool_agent.move_item,             # 移动文件/目录
              ])

async def main():
    """
    主函数 - 处理用户交互循环
    
    这个函数：
    1. 初始化对话历史
    2. 显示欢迎信息
    3. 进入交互循环，处理用户输入
    4. 调用AI代理处理请求
    5. 管理操作确认流程
    6. 维护对话历史状态
    """
    history = []  # 对话历史记录
    print("Agent is ready. I can manage files on your computer.")
    print(f"I am starting in your home directory: {tool_agent.current_working_directory}")
    
    # 主交互循环
    while True:
        final_output = ""
        try:
            # 获取用户输入
            user_input = input("Input: ")
        except (KeyboardInterrupt, EOFError):
            # 处理Ctrl+C或EOF退出
            print("\nExiting...")
            break
            
        # 检查退出命令
        if user_input.lower() in ["exit", "quit"]:
            break

        print("Output: Thinking...")

        # 调用AI代理处理用户输入
        response = await agent.run(user_input, message_history=history)
        
        # 2. 核心修正：使用正确的对象和属性来访问工具的输出
        current_history = list(response.all_messages())
        last_message = current_history[-1] if current_history else None

        # 检查最后一条消息是否是 ToolOutput 类的实例
        if isinstance(last_message, ToolOutput):
            # 正确地通过 .content 属性访问工具结果
            tool_result = last_message.content
            
            if isinstance(tool_result, list):
                final_output = "\n".join(map(str, tool_result))
            else:
                final_output = str(tool_result)
        else:
            # 如果不是工具输出，则使用 response.output
            final_output = response.output

        # 输出AI响应
        print(final_output.strip())
        history = current_history  # 更新对话历史

        # 3. 修正确认流程 - 检查是否需要用户确认
        if tool_agent.CONFIRMATION_TAG in final_output:
            question = final_output.replace(tool_agent.CONFIRMATION_TAG, "").strip()
            print(f"\n[AGENT REQUIRES CONFIRMATION]")
            print(f"  > {question}")
            
            try:
                # 获取用户确认
                user_confirmation = input("  > Proceed? (y/n): ")
                if user_confirmation.lower() in ['y', 'yes']:
                    print("  > Confirmed. Resuming operation...")
                    # 添加确认消息到历史
                    history.append({'role': 'user', 'content': 'Yes, I confirm. Please proceed.'})
                    
                    print("Output: Thinking...")
                    # 重新调用代理执行确认后的操作
                    confirm_response = await agent.run("", message_history=history)
                    
                    # 同样，从历史对象中提取最终结果
                    confirm_history = list(confirm_response.all_messages())
                    confirm_last_message = confirm_history[-1] if confirm_history else None

                    if isinstance(confirm_last_message, ToolOutput):
                        print(confirm_last_message.content)
                    else:
                        print(confirm_response.output)
                        
                    history = confirm_history
                else:
                    print("  > Aborted by user.")
                    history.append({'role': 'user', 'content': 'No, please abort the operation.'})
            except (KeyboardInterrupt, EOFError):
                print("\nOperation aborted.")

if __name__ == "__main__":
    # 运行主函数
    asyncio.run(main())
