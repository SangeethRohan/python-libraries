
import ollama
from langchain_ollama import ChatOllama

from .config import (
    OLLAMA_HOST,
    OLLAMA_MODEL,
    OLLAMA_TEMPERATURE
)


def get_ollama_client(host=None):
    """Create and return an Ollama client."""

    host = host or OLLAMA_HOST

    return ollama.Client(host=host)


def get_available_models(client=None):
    """Get available models from Ollama."""

    client = client or get_ollama_client()

    return client.list().models


def select_model(models):
    """Display models and allow selection."""

    if not models:
        raise RuntimeError("No Ollama models found.")

    print("\nAvailable Ollama Models:\n")

    for index, model in enumerate(models, start=1):
        print(f"{index}. {model.model}")

    while True:
        try:
            choice = int(input("\nSelect a model: "))

            if 1 <= choice <= len(models):
                return models[choice - 1].model

            print("Invalid selection.")

        except ValueError:
            print("Enter a valid number.")


def get_llm(
    model=None,
    host=None,
    temperature=None
):
    """Initialize and return LangChain Ollama model."""

    return ChatOllama(
        model=model or OLLAMA_MODEL,
        temperature=(
            OLLAMA_TEMPERATURE
            if temperature is None
            else temperature
        ),
        base_url=host or OLLAMA_HOST
    )


def connect_ollama(
    model=None,
    host=None,
    temperature=None
):
    """Connect to Ollama and return a LangChain model."""

    client = get_ollama_client(host)

    models = get_available_models(client)

    if not models:
        raise RuntimeError("No Ollama models available.")

    if model is None:
        model = select_model(models)

    else:
        available_models = [m.model for m in models]

        if model not in available_models:
            raise ValueError(
                f"Model '{model}' is not installed."
            )

    return get_llm(
        model=model,
        host=host,
        temperature=temperature
    )
