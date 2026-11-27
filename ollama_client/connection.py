import ollama
from langchain_ollama import ChatOllama

from .config import (
    OLLAMA_HOST,
    OLLAMA_MODEL,
    OLLAMA_TEMPERATURE,
    OLLAMA_MODEL_SELECTION
)


def get_ollama_client(host=None):
    """Create and return an Ollama client."""

    return ollama.Client(host=host or OLLAMA_HOST)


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


def get_llm(model=None, host=None, temperature=None):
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
    """Connect to Ollama using environment configuration."""

    client = get_ollama_client(host)

    models = get_available_models(client)

    if not models:
        raise RuntimeError("No Ollama models available.")

    available_models = [m.model for m in models]

    # Interactive selection if enabled
    if OLLAMA_MODEL_SELECTION and model is None:
        model = select_model(models)

    # Otherwise use the configured environment model
    model = model or OLLAMA_MODEL

    if model not in available_models:
        raise ValueError(
            f"Model '{model}' is not installed. "
            f"Available models: {', '.join(available_models)}"
        )

    return get_llm(
        model=model,
        host=host,
        temperature=temperature
    )