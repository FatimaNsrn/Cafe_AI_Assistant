from flask import Blueprint, request, jsonify

from services.llm_service import call_deepseek
from services.rag_service import CafeRAG

chat_bp = Blueprint("chat", __name__)

# Initialize RAG once (global)
rag = CafeRAG()


@chat_bp.route("/chat", methods=["POST"])
def chat():
    data = request.json
    user_message = data.get("message", "")

    # Query knowledge base
    retrieved_docs = rag.query(user_message)

    context_text = "\n\n".join(retrieved_docs)

    system_prompt = f"""
You are Diyar Café's AI assistant.

Use the following café information to answer:

{context_text}

If the information is not relevant, answer normally.
"""

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_message},
    ]

    reply = call_deepseek(messages)

    return jsonify({"reply": reply})
