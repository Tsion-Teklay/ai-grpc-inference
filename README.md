# AI gRPC Inference Microservice

This project implements an AI inference microservice using Python, gRPC, Protocol Buffers, Docker, Docker Compose, Gemini, and Nginx Layer 7 gRPC load balancing.

## Features

- **Unary RPC:** sentiment analysis with a single request and single response.
- **Server-streaming RPC:** text generation streamed token-by-token.
- **Client-streaming RPC:** batch summarization from multiple streamed chunks.
- **Bidirectional-streaming RPC:** live chat over one persistent duplex connection.
- **Infrastructure:** three backend gRPC server containers behind an Nginx HTTP/2 `grpc_pass` reverse proxy.

## Project Structure

```text
.
├── client/
│   └── client.py
├── common/
│   ├── ai_pb2.py
│   └── ai_pb2_grpc.py
├── nginx/
│   └── nginx.conf
├── protos/
│   └── ai.proto
├── server/
│   ├── Dockerfile
│   └── server.py
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## API Contract

The protobuf contract is defined in `protos/ai.proto`.

The `AIInference` service exposes:

- **`AnalyzeSentiment`** - unary RPC.
- **`GenerateText`** - server-streaming RPC.
- **`Summarize`** - client-streaming RPC.
- **`Chat`** - bidirectional-streaming RPC.

## Environment Setup

Create a `.env` file from the example:

```powershell
Copy-Item .env.example .env
```

Then edit `.env` and add your free Gemini API key:

```env
GEMINI_API_KEY=your_real_gemini_api_key_here
GEMINI_MODEL=gemini-2.5-flash-lite
```

Do not commit `.env` to Git.

## Regenerate Protobuf Files

If you change `protos/ai.proto`, regenerate the Python gRPC files:

```powershell
python -m grpc_tools.protoc -I protos --python_out=common --grpc_python_out=common protos/ai.proto
```

## Build and Run the Mesh

Start the three backend servers and Nginx load balancer:

```powershell
docker compose up --build
```

Nginx listens on local port `5055` and forwards gRPC traffic to:

- `server1:50051`
- `server2:50051`
- `server3:50051`

## Run the Client Tester

In another terminal, install local dependencies if needed:

```powershell
pip install -r requirements.txt
```

Then run:

```powershell
python client/client.py
```

The client connects to the Nginx load balancer at:

```text
localhost:5055
```

It sequentially tests:

- sentiment analysis
- streaming text generation
- streamed batch summarization
- bidirectional live chat

## Expected Output

The terminal should show output similar to:

```text
--- Unary RPC (Sentiment Analysis) ---
Label: POSITIVE
Confidence: 0.9

--- Server Streaming (LLM Generation) ---
Artificial intelligence is ...

--- Client Streaming (Summarization) ---
Summary: AI is transforming many industries including healthcare, finance, and education.

--- Bidirectional Chat ---
[Client]: Hello AI
[AI]: Hello! How can I help you today?
```

## Demo Screenshot

After running the client successfully, take a screenshot of the terminal and save it in the repository, for example:

```text
docs/client-demo.png
```

Then add it here:

![Client Demo 1](docs/client-demo1.png)

![Client Demo 2](docs/client-demo2.png)

## Notes

- The API key is loaded from `.env` by Docker Compose.
- The backend containers do not expose ports directly to the host.
- The client talks only to Nginx, proving the load-balanced path.
- Nginx is configured for HTTP/2 and gRPC using `grpc_pass`.
