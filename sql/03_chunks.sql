-- D15：文档切片
-- 前置：库 knowflow、表 documents 已建（见 01_documents.sql）
-- 用法：mysql -u knowflow -p knowflow < sql/03_chunks.sql

CREATE TABLE IF NOT EXISTS chunks (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  doc_id BIGINT UNSIGNED NOT NULL COMMENT '所属文档，删除文档时级联删除',
  idx INT UNSIGNED NOT NULL COMMENT '片段在文档内的序号，从 0 开始',
  content TEXT NOT NULL,
  embedding BLOB DEFAULT NULL COMMENT '512 维 float32，2048 字节；NULL 表示未向量化',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uk_doc_idx (doc_id, idx),
  FULLTEXT KEY ft_content (content) WITH PARSER ngram,
  CONSTRAINT fk_chunks_document FOREIGN KEY (doc_id)
    REFERENCES documents (id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
