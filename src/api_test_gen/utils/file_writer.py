"""本地文件写入工具。

File Writer（文件写入器）只负责创建目录和写入文本。
它不理解 EndpointSpec，也不决定生成什么内容，从而保持职责单一。
"""

from pathlib import Path


def write_text_file(file_path: str | Path, content: str) -> Path:
    """写入文本文件，并在需要时创建父目录。

    输入是目标文件路径和文本内容，输出是最终写入的 Path。
    V0.1 只做本地文件输出，不接入远程存储或在线平台。
    """
    path = Path(file_path)
    # 生成器只返回字符串，目录创建统一放在这里，避免每个生成器重复处理路径。
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return path
