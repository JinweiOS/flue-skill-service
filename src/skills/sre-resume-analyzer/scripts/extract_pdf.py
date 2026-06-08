#!/usr/bin/env python3
"""
PDF 提取脚本
PDF Extraction Script

使用 pdfplumber 提取 PDF 简历文本，支持错误处理和质量验证
"""

import json
import sys
from pathlib import Path
from typing import Dict, Optional

import pdfplumber
from logger import setup_logger

# 初始化日志
logger = setup_logger("extract_pdf")


class PDFValidationError(Exception):
    """PDF 验证错误"""

    pass


class PDFExtractionError(Exception):
    """PDF 提取错误"""

    pass


class PDFImageError(PDFExtractionError):
    """图片型 PDF 错误（不可分析）"""

    pass


def validate_pdf(pdf_path: Path) -> None:
    """
    验证 PDF 文件

    Args:
        pdf_path: PDF 文件路径

    Raises:
        FileNotFoundError: 文件不存在
        PDFValidationError: 文件不是有效 PDF
    """
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF 文件不存在: {pdf_path}")

    if not pdf_path.is_file():
        raise PDFValidationError(f"路径不是文件: {pdf_path}")

    if pdf_path.suffix.lower() != ".pdf":
        raise PDFValidationError(f"文件不是 PDF 格式: {pdf_path.suffix}")

    # 检查文件大小（最大 50MB）
    file_size = pdf_path.stat().st_size
    max_size = 50 * 1024 * 1024  # 50MB
    if file_size > max_size:
        raise PDFValidationError(
            f"PDF 文件过大 ({file_size / 1024 / 1024:.2f}MB)，最大支持 50MB"
        )


def is_image_pdf(pdf_path: Path) -> bool:
    """
    检测 PDF 是否为图片形式（扫描件/图片型 PDF）

    检测方式：逐页检查，如果文本提取结果为空但页面包含图片，
    则认为该页是图片页。当超过 50% 的页为图片页时，判定为图片型 PDF。

    Args:
        pdf_path: PDF 文件路径

    Returns:
        True 如果 PDF 是图片形式
    """
    try:
        with pdfplumber.open(pdf_path) as pdf:
            if len(pdf.pages) == 0:
                return False

            image_page_count = 0
            total_pages = len(pdf.pages)

            for page in pdf.pages:
                text = (page.extract_text() or "").strip()
                has_images = len(page.images) > 0

                # 图片页判定：没有可提取文本，但页面包含图片
                if has_images and len(text) < 20:
                    image_page_count += 1

            # 超过 50% 的页为图片页，判定为图片型 PDF
            return (image_page_count / total_pages) >= 0.5

    except Exception:
        # 如果检测过程出错，回退到文本提取（不做图片检测）
        return False


def validate_extraction_quality(result: Dict) -> None:
    """
    验证提取质量

    Args:
        result: 提取结果

    Raises:
        PDFExtractionError: 提取质量不达标
    """
    min_char_count = 100  # 最少字符数

    if result["total_char_count"] < min_char_count:
        raise PDFExtractionError(
            f"提取内容过少 ({result['total_char_count']} 字符)，"
            f"可能是扫描版 PDF 或提取失败"
        )


def extract_pdf(pdf_path: Path, strict: bool = True) -> Dict:
    """
    提取 PDF 文本和表格

    Args:
        pdf_path: PDF 文件路径
        strict: 是否严格验证提取质量

    Returns:
        提取结果字典

    Raises:
        FileNotFoundError: 文件不存在
        PDFValidationError: 文件验证失败
        PDFExtractionError: 提取失败
    """
    logger.info(f"开始提取 PDF: {pdf_path.name}")

    # 验证 PDF
    validate_pdf(pdf_path)

    # 检测是否为图片型 PDF（在打开 PDF 前检测，避免重复操作）
    logger.info("检查 PDF 是否为图片形式...")
    if is_image_pdf(pdf_path):
        raise PDFImageError("该 PDF 为图片形式，无法提取文本，请提供文本型 PDF 简历")

    result = {
        "file": str(pdf_path),
        "extraction_method": "pdfplumber",
        "pages": [],
        "full_text": "",
        "tables": [],
    }

    try:
        with pdfplumber.open(pdf_path) as pdf:
            logger.info(f"PDF 总页数: {len(pdf.pages)}")

            for i, page in enumerate(pdf.pages):
                # 提取文本
                text = page.extract_text() or ""

                page_data = {
                    "page_number": i + 1,
                    "text": text,
                    "char_count": len(text),
                }
                result["pages"].append(page_data)
                result["full_text"] += text + "\n\n"

                # 提取表格
                tables = page.extract_tables()
                if tables:
                    for j, table in enumerate(tables):
                        if table:
                            result["tables"].append(
                                {
                                    "page": i + 1,
                                    "table_index": j,
                                    "rows": len(table),
                                    "data": table,
                                }
                            )
                            logger.debug(
                                f"第 {i + 1} 页提取到表格 {j + 1} ({len(table)} 行)"
                            )

            result["total_pages"] = len(result["pages"])
            result["total_char_count"] = len(result["full_text"])
            result["total_tables"] = len(result["tables"])

            logger.info(
                f"提取完成: {result['total_pages']} 页, "
                f"{result['total_char_count']} 字符, "
                f"{result['total_tables']} 个表格"
            )

            # 验证提取质量（严格模式）
            if strict:
                validate_extraction_quality(result)

            return result

    except pdfplumber.PdfError as e:
        logger.error(f"PDF 解析错误: {str(e)}")
        raise PDFExtractionError(f"PDF 解析错误: {str(e)}")
    except Exception as e:
        logger.error(f"提取过程中发生未预期错误: {str(e)}")
        raise PDFExtractionError(f"提取过程中发生未预期错误: {str(e)}")


def main():
    """主函数"""
    if len(sys.argv) < 2:
        print("Usage: python3 extract_pdf.py <pdf_path>")
        sys.exit(1)

    pdf_path = Path(sys.argv[1])

    try:
        result = extract_pdf(pdf_path, strict=True)

        # 只输出文本到 stdout（AI 从 stdout 读取，不生成任何中间文件）
        print(result["full_text"])

        # 日志输出（仅在 AI 不可见的日志中记录元数据）
        logger.info(
            f"提取成功: {result['file']}, "
            f"{result['total_pages']} 页, "
            f"{result['total_char_count']} 字符, "
            f"{result['total_tables']} 个表格"
        )

    except FileNotFoundError as e:
        logger.error(f"文件不存在: {e}")
        print(f"❌ 错误: {e}")
        sys.exit(1)
    except PDFValidationError as e:
        logger.error(f"PDF 验证失败: {e}")
        print(f"❌ 验证失败: {e}")
        sys.exit(1)
    except PDFImageError as e:
        logger.warning(f"图片型 PDF: {e}")
        print(f"❌ {e}")
        sys.exit(1)
    except PDFExtractionError as e:
        logger.error(f"PDF 提取失败: {e}")
        print(f"❌ 提取失败: {e}")
        sys.exit(1)
    except Exception as e:
        logger.error(f"未预期错误: {e}", exc_info=True)
        print(f"❌ 未预期错误: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
