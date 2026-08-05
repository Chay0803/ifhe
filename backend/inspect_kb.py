from pathlib import Path
import chromadb
from config import get_settings
from database import SessionLocal
from models import KnowledgeDocument, KnowledgeChunk

s = get_settings()
print('DATABASE_URL=', s.database_url)
print('CHROMA_DIR=', s.chroma_persist_dir)

# DB counts
db = SessionLocal()
try:
    doc_count = db.query(KnowledgeDocument).count()
    chunk_count = db.query(KnowledgeChunk).count()
    print('KnowledgeDocument rows:', doc_count)
    print('KnowledgeChunk rows:', chunk_count)
    # sample documents mentioning vlsi
    vlsi_docs = db.query(KnowledgeDocument).filter(KnowledgeDocument.title.ilike('%vlsi%') | KnowledgeDocument.title.ilike('%VLSI%')).all()
    print('\nDocs with VLSI in title:', len(vlsi_docs))
    for d in vlsi_docs[:5]:
        print('-', d.title, '-', d.category)
    # sample chunk texts
    chunks = db.query(KnowledgeChunk).limit(5).all()
    print('\nSample chunk texts (first 5):')
    for c in chunks:
        print('-', (c.text or '')[:200].replace('\n',' '))
finally:
    db.close()

# Chroma count
try:
    client = chromadb.PersistentClient(path=s.chroma_persist_dir)
    col = client.get_collection(name=s.chroma_collection_name)
    print('\nChroma count:', col.count())
except Exception as e:
    print('\nChroma collection error:', e)
