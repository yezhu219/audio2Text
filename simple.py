#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import argparse
from zhconv import convert

def traditional_to_simplified_batch(directory, output_dir=None):
    """
    将指定目录下所有txt文件中的繁体字转换为简体字
    
    Args:
        directory (str): 要处理的目录路径
        output_dir (str, optional): 输出目录路径，如果为None则覆盖原文件
    """
    # 确保输出目录存在
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    # 统计处理文件数量
    processed_count = 0
    
    # 遍历目录中的所有文件
    for filename in os.listdir(directory):
        if filename.endswith('.txt'):
            input_path = os.path.join(directory, filename)
            
            # 确定输出路径
            if output_dir:
                output_path = os.path.join(output_dir, filename)
            else:
                output_path = input_path
            
            try:
                # 读取文件内容
                with open(input_path, 'r', encoding='utf-8') as file:
                    content = file.read()
                
                # 转换繁体到简体
                simplified_content = convert(content, 'zh-cn')
                
                # 写入转换后的内容
                with open(output_path, 'w', encoding='utf-8') as file:
                    file.write(simplified_content)
                
                print(f"已处理: {filename}")
                processed_count += 1
                
            except UnicodeDecodeError:
                print(f"编码错误: {filename}，尝试使用其他编码...")
                try:
                    # 尝试使用GBK编码
                    with open(input_path, 'r', encoding='gbk') as file:
                        content = file.read()
                    
                    # 转换繁体到简体
                    simplified_content = convert(content, 'zh-cn')
                    
                    # 写入转换后的内容
                    with open(output_path, 'w', encoding='utf-8') as file:
                        file.write(simplified_content)
                    
                    print(f"已处理(GBK编码): {filename}")
                    processed_count += 1
                    
                except Exception as e:
                    print(f"处理文件 {filename} 时出错: {str(e)}")
            
            except Exception as e:
                print(f"处理文件 {filename} 时出错: {str(e)}")
    
    return processed_count

def main():
    parser = argparse.ArgumentParser(description='使用zhconv将指定目录下txt文件中的繁体字转换为简体字')
    parser.add_argument('directory', help='要处理的目录路径')
    parser.add_argument('-o', '--output', help='输出目录路径（可选，默认为覆盖原文件）')
    
    args = parser.parse_args()
    
    # 检查目录是否存在
    if not os.path.isdir(args.directory):
        print(f"错误: 目录 '{args.directory}' 不存在")
        return
    
    # 执行转换
    print("开始转换...")
    count = traditional_to_simplified_batch(args.directory, args.output)
    print(f"转换完成! 共处理 {count} 个文件")

if __name__ == "__main__":
    main()