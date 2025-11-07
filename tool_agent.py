"""
AI File Manager Agent - 工具函数模块

这个模块包含所有文件系统操作的工具函数，为AI代理提供文件管理能力。
包括目录导航、文件读写、安全检查和操作确认等功能。

主要功能：
- 文件系统操作工具（读取、写入、删除、移动等）
- 安全检查和路径验证
- 操作确认机制
- 跨平台路径处理

作者: AI Assistant
版本: 1.0.0
"""

from pathlib import Path
import os
import shutil
import sys

# --- State and Security Configuration ---

# 1. 状态管理：代理的当前工作目录，初始化为用户的主目录
current_working_directory = Path.home()

# 2. 安全配置：关键目录的黑名单，防止代理在这些路径中执行任何操作
BLACKLISTED_PATHS = set()
if sys.platform == "win32":
    # Windows特定的关键路径
    windir = os.environ.get("WINDIR", "C:\\Windows")
    BLACKLISTED_PATHS.update([
        Path(windir),  # Windows系统目录
        Path(os.environ.get("ProgramFiles", "C:\\Program Files")),  # 程序文件目录
        Path(os.environ.get("ProgramFiles(x86)", "C:\\Program Files (x86)")),  # 32位程序目录
    ])
else:
    # Unix-like系统（Linux, macOS）的关键路径
    BLACKLISTED_PATHS.update([
        Path("/"),        # 根目录
        Path("/bin"),     # 系统二进制文件
        Path("/sbin"),    # 系统管理二进制文件
        Path("/usr/bin"), # 用户二进制文件
        Path("/usr/sbin"),# 用户系统管理二进制文件
        Path("/etc"),     # 系统配置文件
        Path("/System"),  # macOS系统目录
        Path("/private"), # macOS私有目录
    ])

# 确认标签：用于标记需要用户确认的操作
CONFIRMATION_TAG = "[CONFIRMATION_REQUIRED]"

# --- Helper Functions ---


def answer_user(answer: str) -> str:
    """
    当其他文件操作工具都不适用时，使用此工具来直接回答用户的问题或进行聊天。
    这是处理问候、关于AI能力的问题或任何普通对话的默认工具。
    """
    return answer

def _resolve_path(path_str: str) -> Path:
    """
    将字符串路径解析为相对于当前工作目录的完整绝对路径对象
    
    Args:
        path_str: 要解析的路径字符串，可以是相对路径或绝对路径
        
    Returns:
        Path: 解析后的绝对路径对象
    """
    path = Path(path_str)
    if path.is_absolute():
        return path
    return (current_working_directory / path).resolve()

def _is_path_safe(path: Path) -> bool:
    """
    检查给定路径是否在任何黑名单目录之外
    
    Args:
        path: 要检查的路径对象
        
    Returns:
        bool: 如果路径安全（不在黑名单中）返回True，否则返回False
    """
    resolved_path = path.resolve()
    for blacklisted in BLACKLISTED_PATHS:
        if blacklisted in resolved_path.parents or resolved_path == blacklisted:
            return False
    return True

# --- Navigation Tools ---

def get_current_directory() -> str:
    """
    获取代理的当前工作目录
    
    Returns:
        str: 包含当前工作目录路径的字符串
    """
    return f"Current working directory is: {current_working_directory}"

def change_directory(path: str) -> str:
    """
    更改代理的当前工作目录
    
    Args:
        path: 要切换到的目录路径
        
    Returns:
        str: 成功消息或错误信息
    """
    global current_working_directory
    new_path = _resolve_path(path)
    
    if not new_path.exists():
        return f"Error: Directory '{new_path}' does not exist."
    if not new_path.is_dir():
        return f"Error: '{new_path}' is not a directory."
        
    current_working_directory = new_path
    return f"Current directory changed to '{current_working_directory}'"

# --- Filesystem Tools ---

def list_directory_contents(path: str = ".") -> list[str]:
    """
    列出指定目录的内容
    
    Args:
        path: 要列出内容的目录路径，默认为当前目录
        
    Returns:
        list[str]: 目录内容列表或错误信息
    """
    target_path = _resolve_path(path)
    
    if not target_path.is_dir():
        return [f"Error: '{target_path}' is not a directory."]
    
    try:
        contents = [f.name for f in target_path.iterdir()]
        return contents if contents else ["The directory is empty."]
    except Exception as e:
        return [f"An error occurred: {e}"]

def read_file(name: str) -> str:
    """
    读取文件内容
    
    Args:
        name: 要读取的文件名或路径
        
    Returns:
        str: 文件内容或错误信息
    """
    path = _resolve_path(name)
    
    if not _is_path_safe(path):
        return f"Error: Access to '{path}' is forbidden due to security policy."
    if not path.is_file():
        return f"Error: File '{path}' not found."
        
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
        return content
    except Exception as e:
        return f"An error occurred: {e}"

def write_file(name: str, content: str, confirm: bool = False) -> str:
    """
    将内容写入文件，如果文件存在则覆盖
    
    Args:
        name: 要写入的文件名或路径
        content: 要写入的内容
        confirm: 是否已确认操作（用于覆盖现有文件）
        
    Returns:
        str: 成功消息、确认请求或错误信息
    """
    path = _resolve_path(name)
    
    if not _is_path_safe(path):
        return f"Error: Access to '{path}' is forbidden due to security policy."
    
    # 如果文件已存在且未确认，要求用户确认
    if path.exists() and not confirm:
        return f"{CONFIRMATION_TAG} File '{path}' already exists. Are you sure you want to overwrite it?"
    
    try:
        # 确保父目录存在
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        return f"File '{path}' written successfully."
    except Exception as e:
        return f"An error occurred: {e}"
        
def delete_file(name: str, confirm: bool = False) -> str:
    """
    删除文件
    
    Args:
        name: 要删除的文件名或路径
        confirm: 是否已确认操作
        
    Returns:
        str: 成功消息、确认请求或错误信息
    """
    path = _resolve_path(name)

    if not _is_path_safe(path):
        return f"Error: Access to '{path}' is forbidden due to security policy."
    if not path.is_file():
        return f"Error: File '{path}' not found."

    if not confirm:
        return f"{CONFIRMATION_TAG} Are you sure you want to permanently delete the file '{path}'?"

    try:
        os.remove(path)
        return f"File '{path}' deleted successfully."
    except Exception as e:
        return f"An error occurred: {e}"

def create_directory(name: str) -> str:
    """
    创建新目录
    
    Args:
        name: 要创建的目录名或路径
        
    Returns:
        str: 成功消息或错误信息
    """
    path = _resolve_path(name)
    
    if not _is_path_safe(path):
        return f"Error: Access to '{path}' is forbidden due to security policy."
    if path.exists():
        return f"Error: '{path}' already exists."
        
    try:
        path.mkdir(parents=True, exist_ok=True)
        return f"Directory '{path}' created successfully."
    except Exception as e:
        return f"An error occurred: {e}"

def delete_directory(name: str, confirm: bool = False) -> str:
    """
    删除目录及其所有内容
    
    Args:
        name: 要删除的目录名或路径
        confirm: 是否已确认操作
        
    Returns:
        str: 成功消息、确认请求或错误信息
    """
    path = _resolve_path(name)
    
    if not _is_path_safe(path):
        return f"Error: Access to '{path}' is forbidden due to security policy."
    if not path.is_dir():
        return f"Error: Directory '{path}' not found."
        
    if not confirm:
        return f"{CONFIRMATION_TAG} Are you sure you want to permanently delete the directory '{path}' and all its contents?"

    try:
        shutil.rmtree(path)
        return f"Directory '{path}' deleted successfully."
    except Exception as e:
        return f"An error occurred: {e}"

def move_item(source: str, destination: str, confirm: bool = False) -> str:
    """
    移动或重命名文件或目录
    
    Args:
        source: 源文件或目录路径
        destination: 目标路径
        confirm: 是否已确认操作（用于覆盖现有目标）
        
    Returns:
        str: 成功消息、确认请求或错误信息
    """
    source_path = _resolve_path(source)
    dest_path = _resolve_path(destination)
    
    if not _is_path_safe(source_path) or not _is_path_safe(dest_path):
        return "Error: Source or destination path is forbidden due to security policy."
    if not source_path.exists():
        return f"Error: Source '{source_path}' not found."
    
    # 如果目标已存在且未确认，要求用户确认
    if dest_path.exists() and not confirm:
        return f"{CONFIRMATION_TAG} Destination '{dest_path}' already exists. Are you sure you want to overwrite it?"
        
    try:
        shutil.move(str(source_path), str(dest_path))
        return f"Successfully moved '{source_path}' to '{dest_path}'."
    except Exception as e:
        return f"An error occurred: {e}"
