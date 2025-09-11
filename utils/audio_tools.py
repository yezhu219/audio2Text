import os
import ffmpeg

def extract_audio_from_video(video_path, output_audio_path):
    """从视频文件中提取音频"""
    ffmpeg.input(video_path).output(output_audio_path, acodec='pcm_s16le', ac=1, ar='16000').run(overwrite_output=True)


def batch_process_files(file_list, process_func):
    """批量处理文件"""
    results = []
    for f in file_list:
        result = process_func(f)
        results.append(result)
    return results
