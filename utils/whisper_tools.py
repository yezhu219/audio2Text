import whisper
import os

def transcribe_audio(audio_path, model_size="medium"):
    """音频转文本"""
    model = whisper.load_model(model_size)
    # 设置语言为简体中文，使用更适合中文的配置
    result = model.transcribe(
        audio_path,
        language='zh',
        task='transcribe',
        fp16=False
    )
    # 根据音频分段添加换行
    text_segments = []
    for segment in result["segments"]:
        text_segments.append(segment["text"].strip())
    return "\n".join(text_segments)


def generate_subtitle(audio_path, model_size="medium", output_srt=None):
    """生成字幕文件（SRT）"""
    model = whisper.load_model(model_size)
    result = model.transcribe(audio_path, task='transcribe')
    if output_srt:
        with open(output_srt, 'w', encoding='utf-8') as f:
            for seg in result['segments']:
                start = seg['start']
                end = seg['end']
                text = seg['text']
                f.write(f"{seg['id']+1}\n{format_time(start)} --> {format_time(end)}\n{text}\n\n")
    return result

def format_time(seconds):
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    ms = int((seconds - int(seconds)) * 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def subtitle_to_text(subtitle_path, output_txt=None):
    """字幕文件转纯文本"""
    texts = []
    with open(subtitle_path, 'r', encoding='utf-8') as f:
        for line in f:
            if line.strip() and not line[0].isdigit() and '-->' not in line:
                texts.append(line.strip())
    if output_txt:
        with open(output_txt, 'w', encoding='utf-8') as out:
            out.write('\n'.join(texts))
    return '\n'.join(texts)
