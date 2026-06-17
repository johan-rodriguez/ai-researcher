#!/bin/bash

# Start Ollama server in the background
echo "Starting Ollama server..."
/bin/ollama serve &

# Wait for Ollama server to respond using native ollama client
echo "Waiting for Ollama service to start..."
until ollama list > /dev/null 2>&1; do
  sleep 2
done

echo "Ollama service is up! Pulling models..."

# Pull LLM model
echo "Pulling llama3:8b..."
ollama pull llama3:8b

# Pull embedding model
echo "Pulling nomic-embed-text..."
ollama pull nomic-embed-text

echo "Models successfully pulled!"

# Keep container running by waiting on the background serve process
wait
