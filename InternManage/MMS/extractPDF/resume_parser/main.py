#!/usr/bin/env python
# -*- coding:utf-8 -*-
import json
import os
os.environ["CUDA_VISIBLE_DEVICES"] = "-1"
import hanlp
from .convert import transform_pdf
from .split import create_pdf_segments
from .extract import extract_all

print("正在初始化 HanLP NER 模型，请稍候...")
ner_model = hanlp.load(hanlp.pretrained.ner.MSRA_NER_ELECTRA_SMALL_ZH)
print("模型加载完毕！")

def get_all_info(resume_path):
    info = {}
    if resume_path.endswith('pdf'):
        text_list = transform_pdf(resume_path)
        segment_dict = create_pdf_segments(text_list)
        info = extract_all(text_list, segment_dict, ner_model)
        print("解析完成")
    else:
        print('No function to transform!')

    return info


def batch_process_pdf_to_json(pdf_folder, output_folder):
    """
    批量处理文件夹内的 PDF 简历，生成对应 JSON 文件
    :param pdf_folder: 存放 PDF 的文件夹路径
    :param output_folder: JSON 输出文件夹路径
    """
    # 创建输出文件夹（如果不存在）
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    # 遍历文件夹内所有 PDF 文件
    for filename in os.listdir(pdf_folder):
        # 只处理 .pdf 后缀的文件
        if filename.lower().endswith(".pdf"):
            try:
                # 拼接完整 PDF 路径
                pdf_path = os.path.join(pdf_folder, filename)
                print(f"正在处理: {pdf_path}")

                # 解析 PDF 内容（调用你的 get_all_info 函数）
                info = get_all_info(pdf_path)

                # 生成 JSON 字符串（兼容中文，格式化输出）
                json_str = json.dumps(info, ensure_ascii=False, indent=4)

                # 生成输出文件名（PDF 文件名替换为 .json）
                json_filename = os.path.splitext(filename)[0] + ".json"
                json_path = os.path.join(output_folder, json_filename)

                # 保存 JSON 文件（UTF-8 编码）
                with open(json_path, 'w', encoding='utf-8') as f:
                    f.write(json_str)

                print(f"✅ 已生成: {json_path}")

            except Exception as e:
                print(f"❌ 处理 {filename} 失败: {str(e)}")
                continue


if __name__ == "__main__":
    # -------------------------- 配置参数 --------------------------
    import os

    # 1. 动态获取当前 main.py 所在的绝对路径 (resume_parser 目录)
    current_dir = os.path.dirname(os.path.abspath(__file__))

    # 2. 获取上一级目录 (extractPDF 目录)
    parent_dir = os.path.dirname(current_dir)

    # 3. 拼接出绝对路径
    PDF_FOLDER = os.path.join(parent_dir, "data")  # 相当于绝对定位到 extractPDF/data
    OUTPUT_FOLDER = os.path.join(parent_dir, "json_output")  #

    # -------------------------- 执行批量处理 --------------------------
    batch_process_pdf_to_json(PDF_FOLDER, OUTPUT_FOLDER)
    print("\n📌 批量处理完成！所有 JSON 文件已保存至:", OUTPUT_FOLDER)
