import os
import time
import boto3
import streamlit as st
from google import genai
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="KB + Gemini Chat", page_icon="💬")
st.title("Bedrock KB + Gemini Chatbot")

# ✅ Config
aws_region = os.getenv("AWS_REGION", "eu-north-1")
knowledge_base_id = 'P8FZ9YGA09'
os.environ['GEMINI_API_KEY'] = os.getenv("gemini_key")
os.environ["AWS_ACCESS_KEY_ID"] = os.getenv("AWS_ACCESS_KEY_ID")
os.environ["AWS_SECRET_ACCESS_KEY"] = os.getenv("AWS_SECRET_ACCESS_KEY")

# ✅ Initialize Gemini client properly
client = genai.Client()

st.write("This app retrieves context from Bedrock KB and uses Gemini to answer.")

question = st.text_input("Enter your question")


# ✅ Retry + Fallback Function
def generate_response(prompt):
    models = ["gemini-2.5-flash", "gemini-1.5-flash"]

    for model in models:
        for attempt in range(3):
            try:
                response = client.models.generate_content(
                    model=model,
                    contents=prompt
                )
                return response.text

            except Exception as e:
                if "503" in str(e) or "UNAVAILABLE" in str(e):
                    time.sleep(2 ** attempt)  # exponential backoff
                    continue
                else:
                    raise e

    return "⚠️ AI model is busy. Please try again later."


if st.button("Ask"):
    if not knowledge_base_id:
        st.error("Set KNOWLEDGE_BASE_ID.")
    elif not question.strip():
        st.error("Please enter a question.")
    else:
        try:
            # ✅ Bedrock retrieval
            bedrock = boto3.client("bedrock-agent-runtime", region_name=aws_region)

            kb_response = bedrock.retrieve(
                knowledgeBaseId=knowledge_base_id,
                retrievalQuery={"text": question},
                retrievalConfiguration={
                    "vectorSearchConfiguration": {
                        "numberOfResults": 5
                    }
                },
            )

            chunks = []
            for item in kb_response.get("retrievalResults", []):
                text = item.get("content", {}).get("text", "")
                if text:
                    chunks.append(text)

            context = "\n\n".join(chunks)

            prompt = f"""
Answer the user's question using only the context below.

Context:
{context}

Question:
{question}
"""

            # ✅ Gemini call with retry + spinner
            with st.spinner("Thinking..."):
                answer = generate_response(prompt)

            st.subheader("Answer")
            st.write(answer)

            with st.expander("Retrieved Context"):
                st.write(context if context else "No context returned.")

        except Exception as e:
            st.error(f"Error: {str(e)}")
