import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import time
import grpc
import json
import google.generativeai as genai
from concurrent import futures

from common import ai_pb2, ai_pb2_grpc

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash-lite")

if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)


def get_model():
    if not GEMINI_API_KEY:
        return None
    return genai.GenerativeModel(GEMINI_MODEL)


def generate_text(prompt):
    model = get_model()
    if not model:
        return "Gemini API key is not configured. Add GEMINI_API_KEY to your environment."
    try:
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as exc:
        return f"Gemini request failed: {exc}"


def parse_sentiment_response(text):
    try:
        data = json.loads(text)
        label = str(data.get("label", "NEUTRAL")).upper()
        confidence = float(data.get("confidence", 0.5))
    except (json.JSONDecodeError, TypeError, ValueError):
        upper_text = text.upper()
        if "POSITIVE" in upper_text:
            label = "POSITIVE"
            confidence = 0.8
        elif "NEGATIVE" in upper_text:
            label = "NEGATIVE"
            confidence = 0.8
        else:
            label = "NEUTRAL"
            confidence = 0.5

    if label not in {"POSITIVE", "NEGATIVE", "NEUTRAL"}:
        label = "NEUTRAL"
    confidence = max(0.0, min(1.0, confidence))
    return label, confidence


# =========================
# AI SERVICE IMPLEMENTATION
# =========================

class AIInferenceServicer(ai_pb2_grpc.AIInferenceServicer):

    # -------------------------
    # 1. Unary RPC
    # -------------------------
    def AnalyzeSentiment(self, request, context):
        text = request.text

        print(f"[Unary] Received: {text}")

        prompt = (
            "Classify the sentiment of the text as POSITIVE, NEGATIVE, or NEUTRAL. "
            "Return only valid JSON with keys label and confidence. "
            f"Text: {text}"
        )
        label, confidence = parse_sentiment_response(generate_text(prompt))

        return ai_pb2.SentimentResponse(
            label=label,
            confidence=confidence
        )

    # -------------------------
    # 2. Server Streaming RPC
    # -------------------------
    def GenerateText(self, request, context):
        prompt = request.prompt
        print(f"[Stream-Server] Prompt: {prompt}")

        response = generate_text(prompt)

        for word in response.split():
            time.sleep(0.3)  # simulate LLM streaming
            yield ai_pb2.GenerateResponse(token=word)

    # -------------------------
    # 3. Client Streaming RPC
    # -------------------------
    def Summarize(self, request_iterator, context):
        print("[Client-Stream] Receiving chunks...")

        full_text = ""

        for chunk in request_iterator:
            full_text += chunk.text_chunk + " "

        print("[Client-Stream] Full text received")

        prompt = (
            "Summarize the following text in 2 concise sentences:\n\n"
            f"{full_text}"
        )
        summary = generate_text(prompt)

        return ai_pb2.SummarizeResponse(summary=summary)

    # -------------------------
    # 4. Bidirectional Streaming RPC
    # -------------------------
    def Chat(self, request_iterator, context):
        print("[Bidi] Chat started")
        history = []

        for msg in request_iterator:
            print(f"[User]: {msg.text}")
            history.append(f"{msg.role}: {msg.text}")

            prompt = (
                "You are a helpful live chat assistant. Continue the conversation "
                "using the conversation history below. Keep the reply brief.\n\n"
                + "\n".join(history)
            )
            response = generate_text(prompt)
            history.append(f"assistant: {response}")

            yield ai_pb2.ChatMessage(
                role="assistant",
                text=response
            )


# =========================
# START SERVER
# =========================

def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))

    ai_pb2_grpc.add_AIInferenceServicer_to_server(
        AIInferenceServicer(),
        server
    )

    server.add_insecure_port("[::]:50051")
    server.start()

    print("🚀 gRPC AI Server running on port 50051")
    server.wait_for_termination()


if __name__ == "__main__":
    serve()