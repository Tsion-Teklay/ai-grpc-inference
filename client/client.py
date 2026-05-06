import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import grpc
import time

from common import ai_pb2, ai_pb2_grpc



# =========================
# CONNECT TO SERVER
# =========================

def get_stub():
    channel = grpc.insecure_channel("localhost:5055")
    return ai_pb2_grpc.AIInferenceStub(channel)


# =========================
# 1. UNARY RPC TEST
# =========================
def test_unary(stub):
    print("\n--- Unary RPC (Sentiment Analysis) ---")

    request = ai_pb2.SentimentRequest(
        text="This product is really good!"
    )

    response = stub.AnalyzeSentiment(request)

    print("Label:", response.label)
    print("Confidence:", response.confidence)


# =========================
# 2. SERVER STREAMING TEST
# =========================
def test_server_streaming(stub):
    print("\n--- Server Streaming (LLM Generation) ---")

    request = ai_pb2.GenerateRequest(
        prompt="Explain AI in simple terms"
    )

    response_stream = stub.GenerateText(request)

    for chunk in response_stream:
        print(chunk.token, end=" ", flush=True)

    print("\n")


# =========================
# 3. CLIENT STREAMING TEST
# =========================
def test_client_streaming(stub):
    print("\n--- Client Streaming (Summarization) ---")

    def generate_chunks():
        texts = [
            "AI is transforming the world.",
            "It is used in healthcare.",
            "It is used in finance.",
            "It is used in education."
        ]

        for t in texts:
            yield ai_pb2.SummarizeChunk(text_chunk=t)
            time.sleep(0.2)

    response = stub.Summarize(generate_chunks())

    print("Summary:", response.summary)


# =========================
# 4. BIDIRECTIONAL STREAMING TEST
# =========================
def test_bidi(stub):
    print("\n--- Bidirectional Chat ---")

    def request_generator():
        messages = [
            "Hello AI",
            "How are you?",
            "Tell me a joke"
        ]

        for msg in messages:
            print("[Client]:", msg)

            yield ai_pb2.ChatMessage(
                role="user",
                text=msg
            )

            time.sleep(0.5)

    responses = stub.Chat(request_generator())

    for response in responses:
        print("[AI]:", response.text)


# =========================
# MAIN
# =========================
if __name__ == "__main__":
    stub = get_stub()

    test_unary(stub)
    test_server_streaming(stub)
    test_client_streaming(stub)
    test_bidi(stub)