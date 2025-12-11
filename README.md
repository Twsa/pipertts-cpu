# Piper-TTS 文本转语音工具

一个基于 Piper-TTS 的文本转语音工具，支持单文件和递归目录转换，使用 CPU 进行推理。

## 功能特性

- 🎯 **单文件转换**：将单个文本文件转换为语音
- 📁 **递归目录转换**：批量处理目录中的所有文本文件（包括子目录）
- 🏗️ **保持目录结构**：输出文件镜像输入目录结构
- 📥 **自动模型下载**：自动下载默认语音模型
- 📊 **进度显示**：实时显示处理进度
- 🎵 **字幕生成**：可选生成 LRC 格式字幕文件（需要 whisper-lrc）
- 💻 **CPU 模式**：强制使用 CPU 进行推理
- 📦 **pip 安装**：支持通过 pip 安装

## 安装

### 从源码安装

```bash
# 克隆仓库
git clone https://github.com/yourusername/pipertts-cpu.git
cd pipertts-cpu

# 创建虚拟环境（推荐）
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate  # Windows

# 安装 Piper-TTS（需要先安装）
pip install piper-tts

# 安装本项目
pip install -e .
```

### 安装依赖

#### 基本依赖
```bash
pip install -e .
```

#### 字幕生成支持（可选）
```bash
pip install whisper-lrc
```

#### 开发依赖（可选）
```bash
pip install -e ".[dev]"
```

## 使用方法

### 基本命令

```bash
# 查看帮助
pipertts-tool --help

# 检查依赖项
pipertts-tool check-dependencies
```

### 单文件转换

```bash
# 基本转换（输出到指定文件）
pipertts-tool convert input.txt -o output.wav

# 转换到同目录（默认）
pipertts-tool convert input.txt
# 输出：input.txt -> input.wav

# 自动下载模型并转换
pipertts-tool convert input.txt --download-model

# 生成字幕文件
pipertts-tool convert input.txt --generate-subtitle
```

### 目录转换

```bash
# 递归转换目录到自身（默认）
pipertts-tool convert ./texts
# 在 ./texts 目录中生成对应的 .wav 文件

# 递归转换目录到指定目录
pipertts-tool convert ./texts -o ./audio --recursive

# 转换目录并生成字幕
pipertts-tool convert ./texts --generate-subtitle
# 在 ./texts 目录中生成 .wav 和 .lrc 文件
```

### 高级选项

```bash
# 使用自定义模型
pipertts-tool convert input.txt -m model.onnx -c model.json -o output.wav

# 调整语音参数
pipertts-tool convert input.txt -o output.wav --speaker 1 --length-scale 1.2 --volume 1.5

# 调整语速（数值越大语速越慢）
pipertts-tool convert input.txt -o slow.wav --length-scale 1.5
pipertts-tool convert input.txt -o very_slow.wav --length-scale 2.0

# 使用不同音色
pipertts-tool convert input.txt -o female.wav --voice amy
pipertts-tool convert input.txt -o female.wav --voice jessica
pipertts-tool convert input.txt -o high_quality.wav --voice lessac_high
pipertts-tool convert input.txt -o fast.wav --voice lessac_low

# 自定义字幕参数
pipertts-tool convert input.txt -o output.wav --generate-subtitle --subtitle-language en --subtitle-model large
```

### 模型管理

```bash
# 下载默认模型
pipertts-tool download-model

# 列出已下载的模型
pipertts-tool list-models
```

## 命令行选项

### convert 命令

| 选项 | 描述 | 默认值 |
|------|------|--------|
| `-o, --output` | 输出文件或目录路径 | - |
| `--voice` | 选择音色 | amy |
| `-m, --model` | 模型文件路径 (.onnx) | - |
| `-c, --config` | 模型配置文件路径 (.json) | - |
| `-r, --recursive` | 递归处理目录 | True |
| `--download-model` | 自动下载默认模型 | False |
| `-s, --speaker` | 说话人ID | 0 |
| `--length-scale` | 语音长度缩放（语速，越大越慢） | 1.3 |
| `--noise-scale` | 噪声缩放 | 0.667 |
| `--noise-w-scale` | 噪声宽度缩放 | 0.8 |
| `--sentence-silence` | 句间静默时间（秒） | 0.6 |
| `--volume` | 音量倍数 | 1.0 |
| `--generate-subtitle` | 生成字幕文件 | False |
| `--subtitle-language` | 字幕语言 | en |
| `--subtitle-model` | Whisper 模型大小 | base |

## 配置

### 模型存储
默认模型存储位置：`~/.pipertts-tool/models/`

### 支持的文件格式
- **输入**：.txt 文本文件
- **输出**：.wav 音频文件
- **字幕**：.lrc 字幕文件（可选）

## 开发

### 项目结构
```
pipertts-cpu/
├── pipertts_tool/
│   ├── core/           # 核心模块
│   ├── utils/          # 工具模块
│   └── config/         # 配置模块
├── tests/              # 测试文件
├── setup.py            # 安装配置
├── pyproject.toml      # 项目配置
└── requirements.txt    # 依赖列表
```

### 运行测试
```bash
pip install pytest
pytest
```

### 代码格式化
```bash
pip install black
black pipertts_tool/
```

## 常见问题

### Q: 提示找不到 Piper 可执行文件
A: 确保已安装 Piper-TTS：`pip install piper-tts`

### Q: 字幕生成失败
A: 确保已安装 whisper-lrc：`pip install whisper-lrc`

### Q: 模型下载失败
A: 检查网络连接，或使用代理：`export https_proxy=...`

### Q: CPU 模式运行缓慢
A: 这是正常的，CPU 模式比 GPU 慢但兼容性更好

## 许可证

MIT License

## 贡献

欢迎提交 Issue 和 Pull Request！

## 相关链接

- [Piper-TTS GitHub](https://github.com/rhasspy/piper)
- [Piper-Voice Models](https://huggingface.co/rhasspy/piper-voices)
- [whisper-lrc](https://github.com/shiwangini19/whisper-lrc)