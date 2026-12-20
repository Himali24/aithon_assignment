
from langchain_ollama import ChatOllama

from time import perf_counter


llm = ChatOllama(
    model="gpt-oss:20b",
    temperature=0,
    num_ctx=8192,
    num_predict=2048,
)

start = perf_counter()

response = llm.invoke(
    "Explain the difference between an AI agent "
    "and a deterministic workflow in three sentences."
)

elapsed = perf_counter() - start

print("\nResponse:")
print(response.content)

print("\nLatency:")
print(f"{elapsed:.2f} seconds")

print("\nUsage metadata:")
print(response.usage_metadata)

print("\nResponse metadata:")
print(response.response_metadata)
