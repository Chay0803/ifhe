from services.rag_service import answer_with_rag

q = "Tell me about B.Tech - Electronics Engineering (VLSI Design and Technology)"
answer, sources = answer_with_rag(q)
print('ANSWER:\n', answer)
print('\nSOURCES:\n', sources)
