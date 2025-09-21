# 音频/视频转文本系统

## 项目简介
本项目基于 OpenAI Whisper 和 FFmpeg，支持音频、视频批量转文本，自动生成字幕文件，并支持字幕转纯文本。

## 功能特性
- 支持常见视频格式（MP4、AVI、MOV 等）音频提取与识别
- 支持批量文件处理
- 自动生成 SRT/VTT 字幕文件，带时间戳
- 支持导入字幕文件转纯文本

## 技术栈
- Python 3.8+
- Whisper
- FFmpeg

## 快速开始
1. 安装依赖：
   ```bash
   pip install openai-whisper
   pip install ffmpeg-python
   ```
   FFmpeg 需单独安装并配置环境变量。
2. 运行主程序，按提示操作。

## 目录结构
- main.py         主程序入口
- utils/          工具模块（音视频处理、字幕处理等）
- requirements.txt 依赖列表
- README.md       使用说明

## 示例
请参考示例音频、视频及字幕文件。


## 繁体字转换为简体

``` python
python simple.py   ./output -o ./simple
```