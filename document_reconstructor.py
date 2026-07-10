# -*- coding: utf-8 -*-
"""
AlZeini Smart OCR Studio - Document Reconstruction Engine (v1.1).
Converts structured page blocks into Markdown, HTML, DOCX, and PDF with Arabic shaping/BiDi.
"""

import os
import re
import logging
from docx import Document
from docx.shared import Inches, Pt
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

logger = logging.getLogger("ocr_studio")

class DocumentReconstructor:
    def __init__(self, output_dir, config=None):
        self.output_dir = output_dir
        self.config = config or {}
        
        # Load configuration values with defaults
        recon_conf = self.config.get("reconstruction", {})
        self.arabic_font_name = recon_conf.get("arabic_font_name", "Amiri")
        self.arabic_font_path = recon_conf.get("arabic_font_path", "/usr/share/fonts/opentype/fonts-hosny-amiri/Amiri-Regular.ttf")
        self.arabic_font_bold_path = recon_conf.get("arabic_font_bold_path", "/usr/share/fonts/opentype/fonts-hosny-amiri/Amiri-Bold.ttf")

    def shape_arabic(self, text):
        """Tag-aware Arabic Reshaping and Bi-Directional text formatter."""
        if not text:
            return ""
            
        # Quick check: does the text contain any Arabic characters? (0x0600 - 0x06FF)
        if not any(ord(c) in range(0x0600, 0x06FF) for c in text):
            return text
            
        try:
            import arabic_reshaper
            from bidi.algorithm import get_display
            
            # Split by XML/HTML tags to protect tags (like <b>, <br/>) from being reversed
            parts = re.split(r'(</?\w+[^>]*>)', text)
            for i in range(len(parts)):
                part = parts[i]
                if part and not part.startswith('<') and not part.endswith('>'):
                    if any(ord(c) in range(0x0600, 0x06FF) for c in part):
                        reshaped = arabic_reshaper.reshape(part)
                        parts[i] = get_display(reshaped)
            return "".join(parts)
        except ImportError:
            logger.warning("arabic_reshaper or python-bidi not installed. Arabic text will not be shaped.")
            return text
        except Exception as e:
            logger.error(f"Error shaping Arabic text: {e}")
            return text

    def reconstruct(self, pages_blocks, base_name, formats=["md", "html", "docx", "pdf"]):
        """Reconstructs the document into the requested formats."""
        logger.info(f"🛠️ Reconstructing document '{base_name}' in formats: {formats}...")
        
        outputs = {}
        
        if "md" in formats:
            md_path = self.export_to_markdown(pages_blocks, base_name)
            outputs["md"] = md_path
            
        if "html" in formats:
            html_path = self.export_to_html(pages_blocks, base_name)
            outputs["html"] = html_path
            
        if "docx" in formats:
            docx_path = self.export_to_docx(pages_blocks, base_name)
            outputs["docx"] = docx_path
            
        if "pdf" in formats:
            pdf_path = self.export_to_pdf(pages_blocks, base_name)
            outputs["pdf"] = pdf_path
            
        return outputs

    # ================= MARKDOWN EXPORTER =================
    def export_to_markdown(self, pages_blocks, base_name):
        md_filename = f"{base_name}.md"
        md_path = os.path.join(self.output_dir, md_filename)
        
        with open(md_path, "w", encoding="utf-8") as f:
            for page_idx, page_blocks in enumerate(pages_blocks):
                f.write(f"<!-- Page {page_idx + 1} -->\n\n")
                
                for block in page_blocks:
                    b_type = block["type"]
                    
                    if b_type == "heading":
                        level = block.get("level", 1)
                        hashes = "#" * max(1, min(6, level))
                        f.write(f"{hashes} {block['text'].strip()}\n\n")
                        
                    elif b_type == "paragraph":
                        f.write(f"{block['text'].strip()}\n\n")
                        
                    elif b_type == "table":
                        f.write(self._table_to_markdown(block["data"]))
                        f.write("\n\n")
                        
                    elif b_type == "image":
                        f.write(f"![Image]({block['filename']})\n\n")
                        
                f.write("---\n\n")
                
        logger.info(f"Markdown exported successfully: {md_filename}")
        return md_path

    def _table_to_markdown(self, table_data):
        if not table_data or not table_data[0]:
            return ""
        
        md_lines = []
        header = table_data[0]
        md_lines.append("| " + " | ".join(str(cell or "").replace("\n", " ").strip() for cell in header) + " |")
        md_lines.append("| " + " | ".join("---" for _ in header) + " |")
        
        for row in table_data[1:]:
            md_lines.append("| " + " | ".join(str(cell or "").replace("\n", " ").strip() for cell in row) + " |")
            
        return "\n".join(md_lines)

    # ================= HTML EXPORTER =================
    def export_to_html(self, pages_blocks, base_name):
        html_filename = f"{base_name}.html"
        html_path = os.path.join(self.output_dir, html_filename)
        
        css_style = """
        body { font-family: 'Liberation Sans', Arial, sans-serif; margin: 40px auto; max-width: 800px; line-height: 1.6; color: #333; }
        .page { background: white; padding: 40px; border: 1px solid #ddd; margin-bottom: 20px; box-shadow: 0 0 10px rgba(0,0,0,0.05); page-break-after: always; position: relative; }
        .page-num { font-size: 0.8em; color: #888; position: absolute; bottom: 10px; right: 20px; }
        h1 { border-bottom: 2px solid #333; padding-bottom: 5px; color: #111; }
        h2 { border-bottom: 1px solid #666; padding-bottom: 3px; color: #222; }
        p { margin-bottom: 1.2em; text-align: justify; }
        table { border-collapse: collapse; width: 100%; margin: 20px 0; font-size: 0.9em; }
        th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
        th { background-color: #f2f2f2; font-weight: bold; }
        tr:nth-child(even) { background-color: #f9f9f9; }
        img { max-width: 100%; height: auto; display: block; margin: 20px auto; border: 1px solid #ccc; padding: 4px; background: #fff; }
        """
        
        with open(html_path, "w", encoding="utf-8") as f:
            f.write("<!DOCTYPE html>\n<html>\n<head>\n")
            f.write(f"  <meta charset='utf-8'>\n  <title>{base_name}</title>\n")
            f.write(f"  <style>\n{css_style}\n  </style>\n</head>\n<body>\n")
            
            for page_idx, page_blocks in enumerate(pages_blocks):
                f.write(f"  <div class='page' dir='auto'>\n")  # dir='auto' handles default direction
                
                for block in page_blocks:
                    b_type = block["type"]
                    
                    if b_type == "heading":
                        level = block.get("level", 1)
                        f.write(f"    <h{level}>{block['text'].strip()}</h{level}>\n")
                        
                    elif b_type == "paragraph":
                        is_rtl = self._is_arabic(block["text"])
                        direction = "rtl" if is_rtl else "ltr"
                        align = "right" if is_rtl else "justify"
                        f.write(f"    <p dir='{direction}' style='text-align: {align};'>{block['text'].strip()}</p>\n")
                        
                    elif b_type == "table":
                        f.write(self._table_to_html(block["data"]))
                        
                    elif b_type == "image":
                        f.write(f"    <img src='{block['filename']}' alt='Image'>\n")
                        
                f.write(f"    <div class='page-num'>Page {page_idx + 1}</div>\n")
                f.write(f"  </div>\n")
                
            f.write("</body>\n</html>\n")
            
        logger.info(f"HTML exported successfully: {html_filename}")
        return html_path

    def _table_to_html(self, table_data):
        if not table_data or not table_data[0]:
            return ""
        
        html_lines = ["    <table>"]
        header = table_data[0]
        html_lines.append("      <thead>\n        <tr>")
        for cell in header:
            cell_clean = str(cell or '').replace('\n', '<br/>').strip()
            html_lines.append(f"          <th>{cell_clean}</th>")
        html_lines.append("        </tr>\n      </thead>")
        
        html_lines.append("      <tbody>")
        for row in table_data[1:]:
            html_lines.append("        <tr>")
            for cell in row:
                cell_clean = str(cell or '').replace('\n', '<br/>').strip()
                dir_attr = " dir='rtl'" if self._is_arabic(cell_clean) else ""
                html_lines.append(f"          <td{dir_attr}>{cell_clean}</td>")
            html_lines.append("        </tr>")
        html_lines.append("      </tbody>\n    </table>")
        
        return "\n".join(html_lines)

    def _is_arabic(self, text):
        return any(ord(char) in range(0x0600, 0x06FF) for char in text[:100])

    # ================= WORD DOCX EXPORTER =================
    def export_to_docx(self, pages_blocks, base_name):
        docx_filename = f"{base_name}.docx"
        docx_path = os.path.join(self.output_dir, docx_filename)
        
        doc = Document()
        
        for section in doc.sections:
            section.top_margin = Inches(1)
            section.bottom_margin = Inches(1)
            section.left_margin = Inches(1)
            section.right_margin = Inches(1)
            
        for page_idx, page_blocks in enumerate(pages_blocks):
            if page_idx > 0:
                doc.add_page_break()
                
            for block in page_blocks:
                b_type = block["type"]
                
                if b_type == "heading":
                    level = block.get("level", 1)
                    p = doc.add_heading(block["text"].strip(), level=max(1, min(3, level)))
                    p.paragraph_format.space_before = Pt(12)
                    p.paragraph_format.space_after = Pt(6)
                    
                elif b_type == "paragraph":
                    is_rtl = self._is_arabic(block["text"])
                    p = doc.add_paragraph()
                    
                    if is_rtl:
                        p.paragraph_format.alignment = 2  # Right
                        run = p.add_run(block["text"].strip())
                        run.font.rtl = True
                    else:
                        p.paragraph_format.alignment = 3  # Justify
                        p.add_run(block["text"].strip())
                        
                    p.paragraph_format.space_after = Pt(10)
                    
                elif b_type == "table":
                    t_data = block["data"]
                    if t_data and len(t_data) > 0:
                        cols_count = len(t_data[0])
                        t = doc.add_table(rows=len(t_data), cols=cols_count)
                        t.style = 'Table Grid'
                        
                        for r_idx, row in enumerate(t_data):
                            for c_idx, cell_val in enumerate(row):
                                docx_cell = t.cell(r_idx, c_idx)
                                docx_cell.text = str(cell_val or "").strip()
                                
                                if self._is_arabic(docx_cell.text):
                                    docx_cell.paragraphs[0].paragraph_format.alignment = 2
                                    for run in docx_cell.paragraphs[0].runs:
                                        run.font.rtl = True
                        
                        doc.add_paragraph().paragraph_format.space_after = Pt(10)
                        
                elif b_type == "image":
                    abs_path = block["absolute_path"]
                    if os.path.exists(abs_path):
                        try:
                            doc.add_picture(abs_path, width=Inches(5.0))
                            p = doc.add_paragraph()
                            p.paragraph_format.space_after = Pt(10)
                        except Exception as img_err:
                            logger.error(f"Error inserting picture into docx: {img_err}")
                            
        doc.save(docx_path)
        logger.info(f"Word DOCX exported successfully: {docx_filename}")
        return docx_path

    # ================= REPORTLAB PDF EXPORTER =================
    def export_to_pdf(self, pages_blocks, base_name):
        pdf_filename = f"{base_name}_reconstructed.pdf"
        pdf_path = os.path.join(self.output_dir, pdf_filename)
        
        # Load and register fonts
        font_reg = 'Helvetica'
        font_bold = 'Helvetica-Bold'
        
        if os.path.exists(self.arabic_font_path):
            try:
                pdfmetrics.registerFont(TTFont(self.arabic_font_name, self.arabic_font_path))
                if os.path.exists(self.arabic_font_bold_path):
                    pdfmetrics.registerFont(TTFont(f"{self.arabic_font_name}-Bold", self.arabic_font_bold_path))
                    font_bold = f"{self.arabic_font_name}-Bold"
                else:
                    font_bold = self.arabic_font_name
                    
                font_reg = self.arabic_font_name
                logger.info(f"Registered Arabic Unicode Font: {self.arabic_font_name}")
            except Exception as fe:
                logger.error(f"Failed to register custom font {self.arabic_font_name}: {fe}")
        else:
            logger.warning(f"Arabic font path not found: {self.arabic_font_path}. Falling back to standard Helvetica.")

        doc = SimpleDocTemplate(
            pdf_path,
            pagesize=letter,
            leftMargin=54,
            rightMargin=54,
            topMargin=54,
            bottomMargin=54
        )
        
        styles = getSampleStyleSheet()
        
        title_style = ParagraphStyle('PdfH1', parent=styles['Heading1'], fontName=font_bold, fontSize=16, leading=20, spaceBefore=12, spaceAfter=8)
        subtitle_style = ParagraphStyle('PdfH2', parent=styles['Heading2'], fontName=font_bold, fontSize=12, leading=15, spaceBefore=10, spaceAfter=6)
        body_style = ParagraphStyle('PdfBody', parent=styles['Normal'], fontName=font_reg, fontSize=9.5, leading=13.5, spaceAfter=10)
        body_rtl_style = ParagraphStyle('PdfBodyRtl', parent=body_style, alignment=2)  # Right alignment
        
        story = []
        
        for page_idx, page_blocks in enumerate(pages_blocks):
            if page_idx > 0:
                story.append(PageBreak())
                
            for block in page_blocks:
                b_type = block["type"]
                
                if b_type == "heading":
                    text = self.shape_arabic(block["text"].strip())
                    st = title_style if block.get("level", 1) <= 1 else subtitle_style
                    story.append(Paragraph(text, st))
                    
                elif b_type == "paragraph":
                    text = self.shape_arabic(block["text"].strip().replace("\n", "<br/>"))
                    is_rtl = self._is_arabic(block["text"])
                    st = body_rtl_style if is_rtl else body_style
                    story.append(Paragraph(text, st))
                    
                elif b_type == "table":
                    t_data = block["data"]
                    if t_data and len(t_data) > 0:
                        para_table_data = []
                        for row in t_data:
                            para_row = []
                            for cell in row:
                                cell_str = str(cell or "").strip()
                                # Shape text before making Paragraph
                                shaped_cell = self.shape_arabic(cell_str.replace("\n", "<br/>"))
                                is_cell_rtl = self._is_arabic(cell_str)
                                st = body_rtl_style if is_cell_rtl else body_style
                                para_row.append(Paragraph(shaped_cell, st))
                            para_table_data.append(para_row)
                            
                        cols_count = len(t_data[0])
                        col_w = 504 / cols_count
                        t = Table(para_table_data, colWidths=[col_w]*cols_count)
                        t.setStyle(TableStyle([
                            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CCCCCC')),
                            ('VALIGN', (0,0), (-1,-1), 'TOP'),
                            ('TOPPADDING', (0,0), (-1,-1), 4),
                            ('BOTTOMPADDING', (0,0), (-1,-1), 4),
                        ]))
                        story.append(t)
                        story.append(Spacer(1, 10))
                        
                elif b_type == "image":
                    abs_path = block["absolute_path"]
                    if os.path.exists(abs_path):
                        try:
                            story.append(Image(abs_path, width=300, height=200))
                            story.append(Spacer(1, 10))
                        except Exception as img_err:
                            logger.error(f"Error loading image in ReportLab: {img_err}")
                            
        try:
            doc.build(story)
            logger.info(f"PDF reconstructed successfully: {pdf_filename}")
            return pdf_path
        except Exception as build_err:
            logger.error(f"Error rebuilding PDF via ReportLab: {build_err}")
            return None
