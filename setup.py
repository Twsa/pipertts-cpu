"""Setup script for pipertts-tool"""

from setuptools import setup, find_packages
import os

# 读取 README 文件
def read_readme():
    with open("README.md", "r", encoding="utf-8") as fh:
        return fh.read()

# 读取 requirements 文件
def read_requirements():
    with open("requirements.txt", "r", encoding="utf-8") as fh:
        return [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="pipertts-tool",
    version="0.1.0",
    author="Your Name",
    author_email="your.email@example.com",
    description="一个基于 Piper-TTS 的文本转语音工具",
    long_description=read_readme(),
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/pipertts-cpu",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Intended Audience :: End Users/Desktop",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Multimedia :: Sound/Audio :: Speech",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
    ],
    python_requires=">=3.7",
    install_requires=read_requirements(),
    entry_points={
        "console_scripts": [
            "pipertts-tool=pipertts_tool.cli:cli",
        ],
    },
    include_package_data=True,
    zip_safe=False,
    keywords="text-to-speech tts piper-tts speech synthesis cpu",
    project_urls={
        "Bug Reports": "https://github.com/yourusername/pipertts-cpu/issues",
        "Source": "https://github.com/yourusername/pipertts-cpu",
        "Documentation": "https://github.com/yourusername/pipertts-cpu/blob/main/README.md",
    },
)