from services.vector_store import get_vector_store
from database import SessionLocal
from models import KnowledgeChunk

q = "Tell me about B.Tech - Electronics Engineering (VLSI Design and Technology)"
store = get_vector_store()
hits = store.query(q, top_k=10)
print('Chroma hits count:', len(hits))
for i, h in enumerate(hits, 1):
    print(f"\nHit {i}: id={h.get('id')} distance={h.get('distance')}")
    meta = h.get('metadata') or {}
    print(' metadata:', meta)

# Map ids to DB chunks
ids = [h.get('id') for h in hits]
if ids:
    db = SessionLocal()
    try:
        chunks = db.query(KnowledgeChunk).filter(KnowledgeChunk.id.in_(ids)).all()
        chunk_map = {c.id: c for c in chunks}
        print('\nDB chunk lookup:')
        for cid in ids:
            c = chunk_map.get(cid)
            if c:
                print('-', cid, ':', (c.text or '')[:300])
            else:
                print('-', cid, ': NOT FOUND IN DB')
    finally:
        db.close()
else:
    print('No hit ids returned')
