# -*- coding: utf-8 -*-
"""
AlZeini Smart OCR Studio - Document Layout & Structure Analyzer.
Identifies paragraphs, titles, tables, and images, and extracts them with coordinates.
"""

import os
import fitz  # PyMuPDF
import pdfplumber

class LayoutAnalyzer:
    def __init__(self, output_dir):
        self.output_dir = output_dir
        self.images_dir = os.path.join(output_dir, "images")
        os.makedirs(self.images_dir, exist_ok=True)

    def analyze_pdf(self, pdf_path):
        """Analyzes layout of PDF page-by-page, returning structured blocks."""
        print(f"📖 Analyzing PDF layout: {os.path.basename(pdf_path)}...")
        
        # Load PDF using PyMuPDF (best for images and fast metadata) and pdfplumber (best for text and tables)
        doc_fitz = fitz.open(pdf_path)
        
        all_pages_blocks = []
        
        try:
            with pdfplumber.open(pdf_path) as doc_plumber:
                for page_idx in range(len(doc_plumber.pages)):
                    print(f"   Analyzing page {page_idx + 1}/{len(doc_plumber.pages)}...")
                    page_plumber = doc_plumber.pages[page_idx]
                    page_fitz = doc_fitz[page_idx]
                    
                    page_blocks = self._analyze_page(page_idx, page_plumber, page_fitz)
                    all_pages_blocks.append(page_blocks)
        except Exception as e:
            print(f"⚠️ Error during pdfplumber analysis: {e}. Attempting PyMuPDF fallback.")
            all_pages_blocks = self._analyze_pdf_fitz_fallback(doc_fitz)
            
        return all_pages_blocks

    def _analyze_page(self, page_idx, page_plumber, page_fitz):
        """Analyzes a single page layout using both pdfplumber and fitz."""
        page_num = page_idx + 1
        blocks = []
        
        # 1. Extract Tables (using pdfplumber)
        tables = []
        table_bboxes = []
        extracted_tables = page_plumber.find_tables()
        
        for t_idx, table_obj in enumerate(extracted_tables):
            table_data = table_obj.extract()
            # Bounding box in pdfplumber is (x0, top, x1, bottom)
            bbox = table_obj.bbox
            table_bboxes.append(bbox)
            tables.append({
                "type": "table",
                "bbox": bbox,
                "data": table_data,
                "text_content": ""
            })
            
        # 2. Extract Images (using fitz)
        images = []
        image_list = page_fitz.get_images(full=True)
        
        for img_idx, img_info in enumerate(image_list):
            xref = img_info[0]
            base_image = page_fitz.parent.extract_image(xref)
            image_bytes = base_image["image"]
            image_ext = base_image["ext"]
            
            img_name = f"page_{page_num}_img_{img_idx+1}.{image_ext}"
            img_path = os.path.join(self.images_dir, img_name)
            
            with open(img_path, "wb") as f:
                f.write(image_bytes)
                
            # Get image position on page if available
            rects = page_fitz.get_image_rects(xref)
            bbox = None
            if rects:
                r = rects[0]
                bbox = (r.x0, r.y0, r.x1, r.y1)
                
            images.append({
                "type": "image",
                "bbox": bbox,
                "filename": os.path.join("images", img_name),
                "absolute_path": img_path
            })

        # 3. Extract Text Blocks (filtering out text inside tables)
        words = page_plumber.extract_words()
        
        # Group words into lines and then lines into paragraphs
        lines = self._group_words_into_lines(words, table_bboxes)
        paragraphs = self._group_lines_into_paragraphs(lines)
        
        # Combine all elements and sort them vertically (by top coordinate)
        all_elements = []
        all_elements.extend(tables)
        all_elements.extend(images)
        all_elements.extend(paragraphs)
        
        # Sort elements by top coordinate
        # Fallback value of 0.0 if bbox is missing
        all_elements.sort(key=lambda x: x["bbox"][1] if x.get("bbox") else 0.0)
        
        return all_elements

    def _group_words_into_lines(self, words, table_bboxes, tolerance=3.0):
        """Groups individual words sharing the same horizontal band into lines."""
        lines = []
        if not words:
            return lines
            
        # Sort words primarily by top, then by x0
        words.sort(key=lambda w: (w["top"], w["x0"]))
        
        current_line = []
        current_top = words[0]["top"]
        
        for w in words:
            # Check if word falls inside any table bbox
            in_table = False
            for t_box in table_bboxes:
                # t_box: (x0, top, x1, bottom)
                if (t_box[0] - 2 <= w["x0"] <= t_box[2] + 2) and (t_box[1] - 2 <= w["top"] <= t_box[3] + 2):
                    in_table = True
                    break
            if in_table:
                continue
                
            # Check if this word is on the same line (within tolerance)
            if abs(w["top"] - current_top) <= tolerance:
                current_line.append(w)
            else:
                if current_line:
                    lines.append(current_line)
                current_line = [w]
                current_top = w["top"]
                
        if current_line:
            lines.append(current_line)
            
        # Sort words in each line from left to right (or right to left if Arabic,
        # but for coordinates sorting by x0 is generally standard)
        for line in lines:
            line.sort(key=lambda w: w["x0"])
            
        return lines

    def _group_lines_into_paragraphs(self, lines, line_spacing_tolerance=16.0):
        """Groups horizontal lines into paragraphs based on vertical line spacing."""
        paragraphs = []
        if not lines:
            return paragraphs
            
        current_paragraph_lines = [lines[0]]
        current_bottom = lines[0][0]["bottom"]
        
        for line in lines[1:]:
            line_top = line[0]["top"]
            # If line is close to the previous line bottom, group them
            if abs(line_top - current_bottom) <= line_spacing_tolerance:
                current_paragraph_lines.append(line)
            else:
                if current_paragraph_lines:
                    paragraphs.append(self._compile_paragraph_block(current_paragraph_lines))
                current_paragraph_lines = [line]
            current_bottom = line[0]["bottom"]
            
        if current_paragraph_lines:
            paragraphs.append(self._compile_paragraph_block(current_paragraph_lines))
            
        return paragraphs

    def _compile_paragraph_block(self, paragraph_lines):
        """Assembles lines of words into a single text block, classifying it as heading or body."""
        text = ""
        # Determine bounding box
        x0 = min(line[0]["x0"] for line in paragraph_lines)
        top = min(line[0]["top"] for line in paragraph_lines)
        x1 = max(line[-1]["x1"] for line in paragraph_lines)
        bottom = max(line[-1]["bottom"] for line in paragraph_lines)
        
        # Calculate average font size in this block
        font_sizes = []
        for line in paragraph_lines:
            for w in line:
                if "size" in w:
                    font_sizes.append(w["size"])
                # Fallback to fitz-like sizing if plumber misses it
                elif "height" in w:
                    font_sizes.append(w["height"])
                    
        avg_size = sum(font_sizes) / len(font_sizes) if font_sizes else 10.0
        
        # Check if it looks like a Heading:
        # Single line, relatively short text, large font size (e.g. > 12 pt) or bold indicator
        is_single_line = len(paragraph_lines) == 1
        words_count = sum(len(line) for line in paragraph_lines)
        
        # Compile text representation
        lines_text = []
        for line in paragraph_lines:
            lines_text.append(" ".join(w["text"] for w in line))
        text = "\n".join(lines_text)
        
        block_type = "paragraph"
        level = 0
        
        # Simple heading detection heuristic
        if is_single_line and words_count < 15:
            if avg_size >= 16.0:
                block_type = "heading"
                level = 1
            elif avg_size >= 12.5:
                block_type = "heading"
                level = 2
            elif avg_size >= 11.0:
                block_type = "heading"
                level = 3
                
        return {
            "type": block_type,
            "level": level,
            "text": text,
            "bbox": (x0, top, x1, bottom),
            "font_size": avg_size
        }

    def _analyze_pdf_fitz_fallback(self, doc_fitz):
        """Fallback method using PyMuPDF only, in case pdfplumber fails."""
        all_pages_blocks = []
        for page_idx in range(len(doc_fitz)):
            page = doc_fitz[page_idx]
            page_blocks = []
            
            # Extract Text Blocks
            text_blocks = page.get_text("blocks")
            for b in text_blocks:
                x0, y0, x1, y1, text, block_no, block_type = b
                if block_type == 0:  # Text block
                    # Check if single line & short -> heading
                    lines = text.strip().split("\n")
                    is_heading = len(lines) == 1 and len(text.strip()) < 80
                    page_blocks.append({
                        "type": "heading" if is_heading else "paragraph",
                        "level": 1 if is_heading else 0,
                        "text": text.strip(),
                        "bbox": (x0, y0, x1, y1)
                    })
                    
            # Extract Images
            image_list = page.get_images(full=True)
            for img_idx, img_info in enumerate(image_list):
                xref = img_info[0]
                base_image = page.parent.extract_image(xref)
                image_bytes = base_image["image"]
                image_ext = base_image["ext"]
                
                img_name = f"page_{page_idx+1}_fallback_img_{img_idx+1}.{image_ext}"
                img_path = os.path.join(self.images_dir, img_name)
                
                with open(img_path, "wb") as f:
                    f.write(image_bytes)
                    
                page_blocks.append({
                    "type": "image",
                    "bbox": None,
                    "filename": os.path.join("images", img_name),
                    "absolute_path": img_path
                })
                
            all_pages_blocks.append(page_blocks)
        return all_pages_blocks
