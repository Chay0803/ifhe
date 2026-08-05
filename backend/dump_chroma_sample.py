import chromadb
from config import get_settings
s = get_settings()
client = chromadb.PersistentClient(path=s.chroma_persist_dir)
col = client.get_collection(name=s.chroma_collection_name)
print('count=', col.count())
res = col.get(offset=0, limit=5)
print('ids sample:', res.get('ids'))
print('metadatas sample:', res.get('metadatas'))
