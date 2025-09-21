import os
os.environ["XDG_CACHE_HOME"] = os.path.join(os.path.dirname(__file__), "model")

import argparse
from utils.audio_tools import extract_audio_from_video, batch_process_files
from utils.whisper_tools import transcribe_audio, generate_subtitle, subtitle_to_text

def play_notify_sound():
    try:
        if sys.platform.startswith('win'):
            import winsound
            winsound.Beep(1000, 500)  # 1000Hz, 0.5秒
        else:
            import os
            os.system('echo -e "\a"')  # Linux/macOS蜂鸣
    except Exception:
        pass

def process_video(video_path, model_size="medium", out_txt=None, out_srt=None):
    audio_path = video_path + ".wav"
    extract_audio_from_video(video_path, audio_path)
    text = transcribe_audio(audio_path, model_size)
    if out_txt:
        with open(out_txt, 'w', encoding='utf-8') as f:
            f.write(text)
    if out_srt:
        generate_subtitle(audio_path, model_size, out_srt)
    # 删除临时音频文件
    if os.path.exists(audio_path):
        os.remove(audio_path)
    # 删除临时视频文件（如果是上传的临时文件）
    if os.path.exists(video_path) and 'tmp' in video_path:
        os.remove(video_path)
    play_notify_sound()
    return text

def process_audio(audio_path, model_size="medium", out_txt=None, out_srt=None):
    text = transcribe_audio(audio_path, model_size)
    print(out_txt,'out_txt')
    if out_txt:
        with open(out_txt, 'w', encoding='utf-8') as f:
            f.write(text)
    if out_srt:
        generate_subtitle(audio_path, model_size, out_srt)
    # 删除临时音频文件（如果在tmp目录中）
    if os.path.exists(audio_path) and 'tmp' in audio_path:
        os.remove(audio_path)
    play_notify_sound()
    return text

def main():
    parser = argparse.ArgumentParser(description="音频/视频转文本系统")
    parser.add_argument('-i', '--input', nargs='+', required=True, help='输入音频或视频文件列表')
    parser.add_argument('-m', '--model', default='medium', help='Whisper模型大小（tiny, base, small, medium, large）')
    parser.add_argument('--srt', action='store_true', help='生成SRT字幕文件')
    parser.add_argument('--txt', action='store_true', help='生成纯文本文件')
    parser.add_argument('--sub2txt', help='将字幕文件（SRT/VTT）转为纯文本')
    args = parser.parse_args()

    output_dir = os.path.join(os.path.dirname(__file__), 'output')
    os.makedirs(output_dir, exist_ok=True)

    if args.sub2txt:
        txt = subtitle_to_text(args.sub2txt, os.path.join(output_dir, os.path.basename(args.sub2txt) + '.txt'))
        print(f"已生成纯文本: {os.path.join(output_dir, os.path.basename(args.sub2txt) + '.txt')}")
        return

    for f in args.input:
        ext = f.split('.')[-1].lower()
        original_name = os.path.splitext(os.path.basename(f))[0]
        out_txt = os.path.join(output_dir, f"{original_name}.txt") if args.txt else None
        out_srt = os.path.join(output_dir, f"{original_name}.srt") if args.srt else None
        if ext in ['mp4', 'avi', 'mov', 'mkv']:
            print(f"处理视频: {f}")
            process_video(f, args.model, out_txt, out_srt)
        elif ext in ['wav', 'mp3', 'flac', 'aac']:
            print(f"处理音频: {f}")
            process_audio(f, args.model, out_txt, out_srt)
        else:
            print(f"不支持的文件类型: {f}")


# Web UI 部分
import gradio as gr
import tempfile
import uuid
def gradio_process(files, model_size, gen_txt, gen_srt):
    tmp_dir = os.path.join(os.path.dirname(__file__), 'tmp')
    output_dir = os.path.join(os.path.dirname(__file__), 'output')
    os.makedirs(tmp_dir, exist_ok=True)
    os.makedirs(output_dir, exist_ok=True)
    results = []
    
    for f in files:
        ext = f.name.split('.')[-1].lower() if hasattr(f, 'name') else 'tmp'
        try:
            tmp_filename = f"{uuid.uuid4().hex}.{ext}"
            tmp_path = os.path.join(tmp_dir, tmp_filename)
            
            # 尝试直接从原始文件读取二进制内容
            if hasattr(f, 'name'):
                original_path = getattr(f, 'name', None)
                if original_path and os.path.exists(original_path):
                    with open(original_path, 'rb') as source:
                        content = source.read()
                        with open(tmp_path, 'wb') as target:
                            target.write(content)
                else:
                    # 如果原始文件不可访问，尝试从上传对象获取内容
                    content = None
                    if hasattr(f, 'data'):
                        content = f.data
                    elif hasattr(f, 'read'):
                        content = f.read()
                    
                    if content:
                        with open(tmp_path, 'wb') as out:
                            if isinstance(content, str):
                                out.write(content.encode())
                            else:
                                out.write(content)
            
            # 检查文件是否成功写入
            if not os.path.exists(tmp_path) or os.path.getsize(tmp_path) == 0:
                raise Exception(f'文件写入失败或大小为0: {tmp_path}')
            
            
            # 使用原始文件名生成输出文件（确保无路径，仅文件名）
            original_name = os.path.splitext(os.path.basename(f.name))[0]
            out_txt = os.path.join(output_dir, f"{original_name}.txt") if gen_txt else None
            out_srt = os.path.join(output_dir, f"{original_name}.srt") if gen_srt else None
            
            if ext in ['mp4', 'avi', 'mov', 'mkv']:
                text = process_video(tmp_path, model_size, out_txt, out_srt)
            elif ext in ['wav', 'mp3', 'flac', 'aac']:
                text = process_audio(tmp_path, model_size, out_txt, out_srt)
            else:
                text = f"不支持的文件类型: {f.name}"
                
        except Exception as e:
            import traceback
            text = f"处理文件 {getattr(f, 'name', '未知')} 时出错: {str(e)}\n{traceback.format_exc()}"
            
        results.append(text)
    return '\n\n'.join(results)

def launch_webui():
    with gr.Blocks() as demo:
        gr.Markdown("# 音频/视频转文本 WebUI")
        files = gr.File(label="上传音频或视频文件", file_count="multiple")
        model_size = gr.Dropdown(["tiny", "base", "small", "medium", "large"], value="medium", label="Whisper模型大小")
        gen_txt = gr.Checkbox(label="生成纯文本文件", value=True)
        gen_srt = gr.Checkbox(label="生成SRT字幕文件", value=True)
        btn = gr.Button("开始处理")
        output = gr.Textbox(label="识别结果", lines=10)
        btn.click(fn=gradio_process, inputs=[files, model_size, gen_txt, gen_srt], outputs=output)
    demo.launch()

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "webui":
        launch_webui()
    else:
        main()
