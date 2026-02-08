import os
import docx
from datetime import datetime, timedelta
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from config import Config

def extract_text_from_file(file_path, filename):
    """从文件中提取文本"""
    ext = os.path.splitext(filename)[1].lower()
    
    if ext == '.docx':
        try:
            doc = docx.Document(file_path)
            text = '\n'.join([paragraph.text for paragraph in doc.paragraphs])
            return text
        except Exception as e:
            raise Exception(f"无法读取docx文件: {str(e)}")
    elif ext == '.txt':
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                text = f.read()
            return text
        except UnicodeDecodeError:
            # 尝试其他编码
            with open(file_path, 'r', encoding='gbk') as f:
                text = f.read()
            return text
    else:
        raise Exception(f"不支持的文件格式: {ext}")

def count_words(text):
    """统计字数（中英文混合）"""
    # 中文字符数
    chinese_chars = len([c for c in text if '\u4e00' <= c <= '\u9fff'])
    # 英文单词数（按空格分割）
    english_words = len([w for w in text.split() if w.isalnum()])
    # 总字符数
    total_chars = len(text)
    
    return {
        'total_chars': total_chars,
        'chinese_chars': chinese_chars,
        'english_words': english_words,
        'word_count': chinese_chars + english_words  # 简化计算
    }

def call_ai_api(text):
    """调用AI检测API（这里需要替换为实际的API）"""
    # 模拟API调用，实际应该调用真实的AI检测服务
    import random
    
    # 模拟检测结果
    ai_score = round(random.uniform(0.1, 0.3), 2)  # AI生成概率
    human_score = round(1 - ai_score, 2)
    
    # 模拟详细分析
    analysis = {
        'overall_score': ai_score,
        'human_score': human_score,
        'sections': [
            {
                'section': '引言部分',
                'ai_probability': round(random.uniform(0.1, 0.4), 2),
                'analysis': '该部分表现出较高的原创性，语言表达自然流畅。'
            },
            {
                'section': '主体部分',
                'ai_probability': round(random.uniform(0.1, 0.5), 2),
                'analysis': '内容结构清晰，但部分段落可能存在AI辅助痕迹。'
            },
            {
                'section': '结论部分',
                'ai_probability': round(random.uniform(0.1, 0.3), 2),
                'analysis': '结论部分原创性较高，逻辑连贯。'
            }
        ],
        'recommendations': [
            '建议增加个人观点和独特见解',
            '部分段落可以进一步优化表达方式',
            '整体原创性良好，继续保持'
        ]
    }
    
    return analysis

def generate_pdf_report(file_info, text_stats, ai_analysis, output_path):
    """使用ReportLab生成PDF报告（矢量生成）"""
    doc = SimpleDocTemplate(output_path, pagesize=A4)
    story = []
    
    # 样式定义
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#1a1a1a'),
        spaceAfter=30,
        alignment=TA_CENTER
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=16,
        textColor=colors.HexColor('#2c3e50'),
        spaceAfter=12,
        spaceBefore=20
    )
    
    normal_style = styles['Normal']
    normal_style.fontSize = 11
    normal_style.leading = 16
    
    # 标题
    story.append(Paragraph("AI检测报告", title_style))
    story.append(Spacer(1, 0.3*inch))
    
    # 文件信息
    story.append(Paragraph("文件信息", heading_style))
    file_info_data = [
        ['文件名:', file_info['original_filename']],
        ['文件大小:', f"{file_info['file_size'] / 1024:.2f} KB"],
        ['总字符数:', str(text_stats['total_chars'])],
        ['中文字符:', str(text_stats['chinese_chars'])],
        ['英文单词:', str(text_stats['english_words'])],
        ['检测时间:', datetime.now().strftime('%Y-%m-%d %H:%M:%S')]
    ]
    file_table = Table(file_info_data, colWidths=[2*inch, 4*inch])
    file_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#ecf0f1')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 11),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey)
    ]))
    story.append(file_table)
    story.append(Spacer(1, 0.3*inch))
    
    # 检测结果概览
    story.append(Paragraph("检测结果概览", heading_style))
    ai_score = ai_analysis['overall_score']
    human_score = ai_analysis['human_score']
    
    score_data = [
        ['指标', '得分', '说明'],
        ['AI生成概率', f"{ai_score * 100:.1f}%", '数值越低表示原创性越高'],
        ['人工撰写概率', f"{human_score * 100:.1f}%", '数值越高表示原创性越高']
    ]
    score_table = Table(score_data, colWidths=[2*inch, 1.5*inch, 2.5*inch])
    score_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
        ('TOPPADDING', (0, 0), (-1, -1), 10),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('BACKGROUND', (0, 1), (-1, -1), colors.white)
    ]))
    story.append(score_table)
    story.append(Spacer(1, 0.3*inch))
    
    # 详细分析
    story.append(Paragraph("详细分析", heading_style))
    for section in ai_analysis.get('sections', []):
        story.append(Paragraph(f"<b>{section['section']}</b>", normal_style))
        story.append(Paragraph(f"AI生成概率: {section['ai_probability'] * 100:.1f}%", normal_style))
        story.append(Paragraph(f"分析: {section['analysis']}", normal_style))
        story.append(Spacer(1, 0.2*inch))
    
    # 建议
    story.append(Paragraph("改进建议", heading_style))
    for i, rec in enumerate(ai_analysis.get('recommendations', []), 1):
        story.append(Paragraph(f"{i}. {rec}", normal_style))
    
    story.append(Spacer(1, 0.3*inch))
    story.append(Paragraph("<i>本报告由AI检测系统自动生成，仅供参考。</i>", 
                          ParagraphStyle('Footer', parent=normal_style, fontSize=9, 
                                        textColor=colors.grey, alignment=TA_CENTER)))
    
    # 生成PDF
    doc.build(story)
    return output_path

