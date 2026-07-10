# -*- coding: utf-8 -*-
"""
AlZeini Smart OCR Studio - Document Memory Engine.
Builds a local SQLite database with Full-Text Search (FTS5) to index book content.
Allows semantic-like query execution and page search across books.
"""

import os
import sqlite3
import logging

logger = logging.getLogger("ocr_studio")

class DocumentMemory:
    def __init__(self, db_path):
        self.db_path = db_path
        self._initialize_database()

    def _initialize_database(self):
        """Initializes relational tables and SQLite FTS5 Full-Text Search indexes."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # 1. Create relational table for document structure
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS document_elements (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    file_hash TEXT,
                    book_title TEXT,
                    page_num INTEGER,
                    block_idx INTEGER,
                    block_type TEXT,
                    text TEXT,
                    heading_level INTEGER,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Create indexing on file_hash for fast lookups
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_file_hash ON document_elements(file_hash)")
            
            # 2. Create FTS5 virtual table for full-text search indexing
            # Note: FTS5 is natively compiled in SQLite on Ubuntu 24.04
            try:
                cursor.execute("""
                    CREATE VIRTUAL TABLE IF NOT EXISTS fts_elements USING fts5(
                        element_id UNINDEXED,
                        book_title,
                        page_num UNINDEXED,
                        block_type,
                        text
                    )
                """)
                self.fts_enabled = True
            except sqlite3.OperationalError as oe:
                logger.warning(f"FTS5 virtual table setup failed: {oe}. Falling back to LIKE search.")
                self.fts_enabled = False
                
            conn.commit()
            conn.close()
        except Exception as e:
            logger.error(f"Failed to initialize SQLite Document Memory database: {e}")
            self.fts_enabled = False

    def index_document(self, file_hash, book_title, pages_blocks):
        """Indexes all extracted page blocks of a document into the database."""
        logger.info(f"💾 Indexing document '{book_title}' into local Document Memory...")
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Clean up old records for this document if re-indexing (to avoid duplicates)
            cursor.execute("DELETE FROM document_elements WHERE file_hash = ?", (file_hash,))
            if self.fts_enabled:
                cursor.execute("DELETE FROM fts_elements WHERE book_title = ?", (book_title,))
                
            inserted_count = 0
            
            for page_idx, page_blocks in enumerate(pages_blocks):
                page_num = page_idx + 1
                for b_idx, block in enumerate(page_blocks):
                    if block["type"] not in ["paragraph", "heading"]:
                        continue
                        
                    text_content = block["text"].strip()
                    if not text_content:
                        continue
                        
                    block_type = block["type"]
                    heading_lvl = block.get("level", 0)
                    
                    # 1. Insert into relational table
                    cursor.execute("""
                        INSERT INTO document_elements (file_hash, book_title, page_num, block_idx, block_type, text, heading_level)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, (file_hash, book_title, page_num, b_idx, block_type, text_content, heading_lvl))
                    
                    element_id = cursor.lastrowid
                    
                    # 2. Insert into FTS5 virtual table
                    if self.fts_enabled:
                        cursor.execute("""
                            INSERT INTO fts_elements (element_id, book_title, page_num, block_type, text)
                            VALUES (?, ?, ?, ?, ?)
                        """, (element_id, book_title, page_num, block_type, text_content))
                        
                    inserted_count += 1
                    
            conn.commit()
            conn.close()
            logger.info(f"   Indexed {inserted_count} text blocks in SQLite Document Memory.")
            return inserted_count
        except Exception as e:
            logger.error(f"Failed to index document in Document Memory: {e}")
            return 0

    def search(self, query_str, book_title=None):
        """Performs full-text queries over indexed content."""
        results = []
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            if self.fts_enabled:
                # Use FTS5 MATCH query
                if book_title:
                    cursor.execute("""
                        SELECT page_num, block_type, text FROM fts_elements 
                        WHERE book_title = ? AND text MATCH ?
                    """, (book_title, query_str))
                else:
                    cursor.execute("""
                        SELECT book_title, page_num, block_type, text FROM fts_elements 
                        WHERE text MATCH ?
                    """, (query_str,))
            else:
                # Fallback to standard LIKE matching
                like_str = f"%{query_str}%"
                if book_title:
                    cursor.execute("""
                        SELECT page_num, block_type, text FROM document_elements 
                        WHERE book_title = ? AND text LIKE ?
                    """, (book_title, like_str))
                else:
                    cursor.execute("""
                        SELECT book_title, page_num, block_type, text FROM document_elements 
                        WHERE text LIKE ?
                    """, (like_str,))
                    
            results = cursor.fetchall()
            conn.close()
        except Exception as e:
            logger.error(f"Error performing search query in Document Memory: {e}")
            
        return results
