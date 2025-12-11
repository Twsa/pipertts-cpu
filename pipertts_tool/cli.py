"""Piper-TTS 文本转语音工具 CLI"""

import logging
import sys
from pathlib import Path
from typing import Optional

import click

from .core.tts_engine import TTSEngine
from .core.file_processor import FileProcessor
from .core.model_manager import ModelManager
from .core.subtitle_generator import SubtitleGenerator
from .utils.progress import ProgressBar, FileProgress
from .config.settings import DEFAULT_MODEL, VOICE_MODELS, DEFAULT_VOICE

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@click.group()
@click.version_option(version="0.1.0", prog_name="pipertts-tool")
@click.option('--verbose', '-v', is_flag=True, help='启用详细输出')
@click.pass_context
def cli(ctx, verbose):
    """Piper-TTS 文本转语音工具

    一个基于 Piper-TTS 的文本转语音工具，支持单文件和递归目录转换。
    """
    if verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    # 确保上下文对象存在
    ctx.ensure_object(dict)


@cli.command()
@click.argument('input_path', type=click.Path(exists=True, path_type=Path))
@click.option('--output', '-o', type=click.Path(path_type=Path),
              help='输出文件或目录路径')
@click.option('--voice', type=click.Choice(list(VOICE_MODELS.keys())),
              default='amy', help='选择音色')
@click.option('--model', '-m', type=click.Path(exists=True, path_type=Path),
              help='模型文件路径 (.onnx)')
@click.option('--config', '-c', type=click.Path(exists=True, path_type=Path),
              help='模型配置文件路径 (.json)')
@click.option('--recursive', '-r', is_flag=True, default=True,
              help='递归处理目录中的文件')
@click.option('--download-model', is_flag=True,
              help='自动下载默认模型')
@click.option('--speaker', '-s', type=int, default=0,
              help='说话人ID (默认: 0)')
@click.option('--length-scale', type=float, default=1.3,
              help='语音长度缩放 (默认: 1.3)')
@click.option('--noise-scale', type=float, default=0.667,
              help='噪声缩放 (默认: 0.667)')
@click.option('--noise-w-scale', type=float, default=0.8,
              help='噪声宽度缩放 (默认: 0.8)')
@click.option('--sentence-silence', type=float, default=0.6,
              help='句间静默时间（秒）(默认: 0.6)')
@click.option('--volume', type=float, default=1.0,
              help='音量倍数 (默认: 1.0)')
@click.option('--generate-subtitle', is_flag=True,
              help='生成 LRC 格式字幕文件')
@click.option('--subtitle-language', default='en',
              help='字幕语言 (默认: en)')
@click.option('--subtitle-model', default='base',
              type=click.Choice(['tiny', 'base', 'small', 'medium', 'large']),
              help='Whisper 模型大小 (默认: base)')
@click.pass_context
def convert(ctx, input_path, output, voice, model, config, recursive, download_model,
            speaker, length_scale, noise_scale, noise_w_scale,
            sentence_silence, volume, generate_subtitle, subtitle_language, subtitle_model):
    """将文本文件转换为语音文件

    INPUT_PATH: 输入文件或目录路径
    """
    try:
        # 初始化模型管理器
        model_manager = ModelManager()

        # 获取模型路径
        if not model or not config:
            # 优先使用音色选择
            model, config = model_manager.get_voice_model_paths(voice)

            if not model or not config:
                if download_model:
                    click.echo(f"正在下载音色模型: {VOICE_MODELS[voice]['name']}...")
                    click.echo(f"描述: {VOICE_MODELS[voice]['description']}")
                    with ProgressBar(description="下载模型") as pbar:
                        model, config = model_manager.download_voice_model(voice)
                    if not model or not config:
                        click.echo("模型下载失败", err=True)
                        sys.exit(1)
                else:
                    click.echo(f"未找到音色 '{voice}' 的模型文件，请使用 --download-model 下载", err=True)
                    sys.exit(1)

        # 验证模型
        if not model_manager.verify_model(model, config):
            click.echo("模型验证失败", err=True)
            sys.exit(1)

        # 初始化 TTS 引擎
        tts_engine = TTSEngine(model, config)

        # 初始化文件处理器
        file_processor = FileProcessor(tts_engine)

        # 获取输出路径
        output_path = file_processor.get_output_path(input_path, output, recursive)
        if not output_path:
            click.echo("无效的输出路径", err=True)
            sys.exit(1)

        # 准备 TTS 参数
        tts_kwargs = {
            'speaker': speaker,
            'length_scale': length_scale,
            'noise_scale': noise_scale,
            'noise_w_scale': noise_w_scale,
            'sentence_silence': sentence_silence,
            'volume': volume,
        }

        # 处理文件
        if input_path.is_file():
            # 单文件处理
            click.echo(f"处理文件: {input_path}")
            success = file_processor.process_single_file(
                input_path, output_path, **tts_kwargs
            )
            if success:
                click.echo(f"转换成功: {output_path}")
            else:
                click.echo("转换失败", err=True)
                sys.exit(1)

            # 生成字幕
            if generate_subtitle:
                _generate_subtitle_for_file(output_path, subtitle_language, subtitle_model)

        elif input_path.is_dir():
            # 目录处理
            files = file_processor.get_file_list(input_path, recursive)
            if not files:
                click.echo("未找到支持的文本文件", err=True)
                sys.exit(1)

            click.echo(f"找到 {len(files)} 个文本文件")

            # 处理所有文件
            success_count, total_count = file_processor.process_directory(
                input_path, output_path, recursive, **tts_kwargs
            )

            if success_count == 0:
                click.echo("没有文件转换成功", err=True)
                sys.exit(1)

            click.echo(f"转换完成: {success_count}/{total_count} 个文件成功")

            # 批量生成字幕
            if generate_subtitle:
                _generate_subtitle_for_directory(
                    output_path, recursive, subtitle_language, subtitle_model
                )

    except Exception as e:
        logger.exception("处理过程中出错")
        click.echo(f"错误: {str(e)}", err=True)
        sys.exit(1)


def _generate_subtitle_for_file(audio_file: Path, language: str, model: str):
    """为单个音频文件生成字幕"""
    try:
        subtitle_generator = SubtitleGenerator()
        if not subtitle_generator.verify_whisper_lrc():
            click.echo("警告: whisper-lrc 未安装，跳过字幕生成", err=True)
            return

        click.echo(f"正在生成字幕: {audio_file}")
        subtitle_file = subtitle_generator.generate_subtitle(
            audio_file, language=language, model=model
        )
        if subtitle_file:
            click.echo(f"字幕生成成功: {subtitle_file}")
    except Exception as e:
        click.echo(f"字幕生成失败: {str(e)}", err=True)


def _generate_subtitle_for_directory(output_dir: Path, recursive: bool,
                                    language: str, model: str):
    """为目录中的所有音频文件批量生成字幕"""
    try:
        subtitle_generator = SubtitleGenerator()
        if not subtitle_generator.verify_whisper_lrc():
            click.echo("警告: whisper-lrc 未安装，跳过字幕生成", err=True)
            return

        # 查找所有音频文件
        audio_files = []
        pattern = "**/*.wav" if recursive else "*.wav"
        for audio_file in output_dir.glob(pattern):
            audio_files.append(audio_file)

        if not audio_files:
            click.echo("未找到音频文件", err=True)
            return

        click.echo(f"正在生成 {len(audio_files)} 个字幕文件...")

        generated = subtitle_generator.generate_batch_subtitles(
            audio_files, language=language, model=model
        )

        click.echo(f"字幕生成完成: {len(generated)}/{len(audio_files)} 个文件成功")

    except Exception as e:
        click.echo(f"批量字幕生成失败: {str(e)}", err=True)


@cli.command()
@click.option('--force', is_flag=True, help='强制重新下载')
def download_model(force):
    """下载默认语音模型"""
    try:
        model_manager = ModelManager()
        click.echo("正在下载默认模型...")

        with ProgressBar(description="下载模型") as pbar:
            model_path, config_path = model_manager.download_default_model(force)

        if model_path and config_path:
            click.echo(f"模型下载成功: {model_manager.model_dir}")
        else:
            click.echo("模型下载失败", err=True)
            sys.exit(1)

    except Exception as e:
        logger.exception("下载模型时出错")
        click.echo(f"错误: {str(e)}", err=True)
        sys.exit(1)


@cli.command()
def voices():
    """列出所有可用音色"""
    click.echo("可用音色:")
    for voice_id, voice_info in VOICE_MODELS.items():
        marker = " (默认)" if voice_id == DEFAULT_VOICE else ""
        click.echo(f"  {voice_id}{marker}")
        click.echo(f"    {voice_info['name']}")
        click.echo(f"    {voice_info['description']}")
        click.echo()


@cli.command()
def list_models():
    """列出所有已下载的模型"""
    try:
        model_manager = ModelManager()
        models = model_manager.list_models()

        if not models:
            click.echo("未找到已下载的模型")
            click.echo("\n提示: 使用 'pipertts-tool download-model' 下载默认模型")
            click.echo("或使用 'pipertts-tool convert --download-model --voice <音色名>' 下载指定音色")
            return

        click.echo("已下载的模型:")
        for name, (model_path, config_path) in models.items():
            size_mb = model_path.stat().st_size / (1024 * 1024)
            # 尝试找到对应的音色信息
            voice_name = "未知"
            for vid, vinfo in VOICE_MODELS.items():
                if Path(vinfo["model_url"]).name == model_path.name:
                    voice_name = vinfo["name"]
                    break
            click.echo(f"  {name}: {size_mb:.1f}MB - {voice_name}")

    except Exception as e:
        logger.exception("列出模型时出错")
        click.echo(f"错误: {str(e)}", err=True)
        sys.exit(1)


@cli.command()
def check_dependencies():
    """检查依赖项"""
    click.echo("检查依赖项...")

    # 检查 piper
    try:
        from .core.tts_engine import TTSEngine
        TTSEngine()
        click.echo("✓ Piper-TTS: 已安装")
    except Exception as e:
        click.echo(f"✗ Piper-TTS: {str(e)}")

    # 检查 whisper-lrc
    try:
        subtitle_generator = SubtitleGenerator()
        if subtitle_generator.verify_whisper_lrc():
            click.echo("✓ whisper-lrc: 已安装")
        else:
            click.echo("✗ whisper-lrc: 未安装或不可用")
    except Exception as e:
        click.echo(f"✗ whisper-lrc: {str(e)}")

    # 检查模型
    try:
        model_manager = ModelManager()
        model, config = model_manager.get_default_model_paths()
        if model and config:
            click.echo("✓ 默认模型: 已下载")
        else:
            click.echo("✗ 默认模型: 未下载")
    except Exception as e:
        click.echo(f"✗ 默认模型: {str(e)}")


if __name__ == '__main__':
    cli()