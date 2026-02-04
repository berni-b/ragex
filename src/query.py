import os
from anthropic import Anthropic
from db import get_connection
from embed import embed_query

TOP_K = 5


def retrieve(query: str, top_k: int = TOP_K) -> list[dict]:
    embedding = embed_query(query)

    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT source, content, 1 - (embedding <=> %s::vector) as similarity
        FROM chunks
        ORDER BY embedding <=> %s::vector
        LIMIT %s
    """, (embedding, embedding, top_k))

    results = [
        {"source": row[0], "content": row[1], "similarity": row[2]}
        for row in cur.fetchall()
    ]
    cur.close()
    conn.close()
    return results


def generate_answer(query: str, context: list[dict]) -> str:
    client = Anthropic()

    context_text = "\n\n---\n\n".join(
        f"[Source: {c['source']}]\n{c['content']}" for c in context
    )

    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1024,
        messages=[
            {
                "role": "user",
                "content": f"""Based on the following context, answer the question. If the answer cannot be found in the context, say so.

Context:
{context_text}

Question: {query}"""
            }
        ]
    )
    return message.content[0].text


def rag_query(query: str) -> str:
    print(f"Retrieving relevant chunks for: {query}")
    context = retrieve(query)

    print(f"Found {len(context)} chunks, generating answer...")
    for i, c in enumerate(context, 1):
        print(f"  {i}. [{c['source']}] (similarity: {c['similarity']:.3f})")

    answer = generate_answer(query, context)
    return answer


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        query = " ".join(sys.argv[1:])
    else:
        query = input("Enter your question: ")

    answer = rag_query(query)
    print(f"\nAnswer:\n{answer}")
