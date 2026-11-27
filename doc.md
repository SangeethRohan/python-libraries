# Ollama Python Client Library

A reusable Python library for connecting Python applications to an
Ollama server, discovering installed models, selecting a model, and
creating LangChain `ChatOllama` instances.

This document covers the initial setup on Ubuntu and how to reuse the
library from other Python projects.

------------------------------------------------------------------------

## 1. Architecture

The Ollama server runs on a Windows desktop, while Python applications
run on the Ubuntu server.

``` text
Windows desktop
└── Ollama
    ├── API: http://192.168.181.121:11434
    └── Models: qwen3:8b, ...

Ubuntu server
├── Python-Libraries/
│   └── ollama-client library
└── Projects/
    ├── ai-chatbot/
    ├── django-app/
    └── fastapi-app/
```

Each project has its own `.env` file. This allows projects to use
different models or model settings while sharing the same Python
library.

> Replace `192.168.181.121` with the actual IP address of the Windows
> machine running Ollama if it changes.

## 2. Prerequisites

On Ubuntu, install Python, virtual-environment support, and Git if
required:

``` bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip git
```

Confirm Python and pip are available:

``` bash
python3 --version
python3 -m pip --version
```

Confirm that the Ubuntu server can reach Ollama on Windows:

``` bash
curl http://192.168.181.121:11434/api/tags
```

The response should contain the models installed on the Windows Ollama
server.

If the request fails, check:

1.  Ollama is running on Windows.
2.  Ollama is listening on the network interface, not only `localhost`.
3.  Windows Firewall permits inbound TCP traffic on port `11434` from
    the Ubuntu server.
4.  Both machines can communicate over the LAN.

For LAN access, configure Ollama on Windows with
`OLLAMA_HOST=0.0.0.0:11434`, then restart Ollama. Restrict the Windows
Firewall rule to the Ubuntu server's IP address and a trusted network
profile. Do not expose the unauthenticated Ollama API directly to the
public internet.

## 3. Create the shared library

Use this directory structure:

``` text
~/Python-Libraries/
├── .venv/
├── pyproject.toml
└── ollama_client/
    ├── __init__.py
    ├── config.py
    └── connection.py
```

Create the directory and virtual environment:

``` bash
mkdir -p ~/Python-Libraries/ollama_client
cd ~/Python-Libraries

python3 -m venv .venv
source .venv/bin/activate
```

### 3.1 Create `pyproject.toml`

Create `~/Python-Libraries/pyproject.toml`:

``` toml
[build-system]
requires = ["setuptools>=68"]
build-backend = "setuptools.build_meta"

[project]
name = "ollama-client"
version = "0.1.0"
description = "Reusable Ollama client helpers for Python applications"
requires-python = ">=3.10"
dependencies = [
    "ollama",
    "langchain-ollama",
    "python-dotenv"
]

[tool.setuptools.packages.find]
include = ["ollama_client*"]
```

### 3.2 Create `config.py`

Create `~/Python-Libraries/ollama_client/config.py`:

``` python
import os
from dotenv import load_dotenv

# Load the .env file from the current working directory (the project root
# when the application is started from that directory).
load_dotenv()

OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen3:8b")
OLLAMA_TEMPERATURE = float(os.getenv("OLLAMA_TEMPERATURE", "0.7"))
```

**Configuration note:** `load_dotenv()` searches for a `.env` file using
python-dotenv's discovery behavior. For predictable behavior in
applications launched from different directories (for example, Django
management commands or services), load the project's `.env` explicitly
before importing `ollama_client`, as shown in section 6. The library
defaults are used when a variable is not set.

### 3.3 Create `connection.py`

Create `~/Python-Libraries/ollama_client/connection.py`:

``` python
import ollama
from langchain_ollama import ChatOllama

from .config import (
    OLLAMA_HOST,
    OLLAMA_MODEL,
    OLLAMA_TEMPERATURE,
)


def get_ollama_client(host=None):
    """Create an Ollama Python client."""
    return ollama.Client(host=host or OLLAMA_HOST)


def get_available_models(client=None):
    """Return the models currently available on the Ollama server."""
    client = client or get_ollama_client()
    return client.list().models


def select_model(models):
    """Display available models and return the user's selection."""
    if not models:
        raise RuntimeError("No Ollama models found.")

    print("\\nAvailable Ollama models:\\n")
    for index, model in enumerate(models, start=1):
        print(f"{index}. {model.model}")

    while True:
        try:
            choice = int(input("\\nSelect a model: "))
            if 1 <= choice <= len(models):
                return models[choice - 1].model
            print("Invalid selection. Choose a number from the list.")
        except ValueError:
            print("Enter a valid number.")


def get_llm(model=None, host=None, temperature=None):
    """Create a LangChain ChatOllama model instance."""
    return ChatOllama(
        model=model or OLLAMA_MODEL,
        temperature=(
            OLLAMA_TEMPERATURE if temperature is None else temperature
        ),
        base_url=host or OLLAMA_HOST,
    )


def connect_ollama(model=None, host=None, temperature=None):
    """
    Connect to Ollama and return a LangChain ChatOllama instance.

    If model is omitted, the user can select from the server's installed
    models. If model is provided, it must be installed on the server.
    """
    client = get_ollama_client(host)
    models = get_available_models(client)

    if not models:
        raise RuntimeError("No Ollama models are available on the server.")

    if model is None:
        model = select_model(models)
    else:
        available_models = [item.model for item in models]
        if model not in available_models:
            raise ValueError(
                f"Model '{model}' is not installed on the Ollama server."
            )

    return get_llm(
        model=model,
        host=host,
        temperature=temperature,
    )
```

### 3.4 Create `__init__.py`

Create `~/Python-Libraries/ollama_client/__init__.py`:

``` python
from .connection import (
    get_ollama_client,
    get_available_models,
    select_model,
    get_llm,
    connect_ollama,
)

from .config import (
    OLLAMA_HOST,
    OLLAMA_MODEL,
    OLLAMA_TEMPERATURE,
)

__all__ = [
    "get_ollama_client",
    "get_available_models",
    "select_model",
    "get_llm",
    "connect_ollama",
    "OLLAMA_HOST",
    "OLLAMA_MODEL",
    "OLLAMA_TEMPERATURE",
]
```

## 4. Install the library

With the library virtual environment activated, run:

``` bash
cd ~/Python-Libraries
source .venv/bin/activate

python -m pip install --upgrade pip
pip install -e .
```

The `-e` option installs the package in editable mode. The installed
package points to the source directory, so changes made to
`ollama_client/` are available to projects without reinstalling the
package.

Check the installation:

``` bash
pip show ollama-client
python -c "from ollama_client import connect_ollama; print('Import successful')"
```

## 5. Reuse the library in another project

Example project structure:

``` text
~/Projects/ai-chatbot/
├── .venv/
├── .env
├── .gitignore
└── main.py
```

Create a project and its virtual environment:

``` bash
mkdir -p ~/Projects/ai-chatbot
cd ~/Projects/ai-chatbot

python3 -m venv .venv
source .venv/bin/activate
```

Install the shared library into this project's virtual environment:

``` bash
pip install -e ~/Python-Libraries
```

This installs the library and its declared dependencies into the active
project environment. Repeat this installation command for each project
that needs the library, using that project's activated virtual
environment.

## 6. Configure each project with `.env`

Create `~/Projects/ai-chatbot/.env`:

``` env
# Ollama server address
OLLAMA_HOST=http://192.168.181.121:11434

# Default model installed on the Ollama server
OLLAMA_MODEL=qwen3:8b

# Generation temperature
OLLAMA_TEMPERATURE=0.7
```

To ensure the correct project `.env` is loaded regardless of the
directory from which the app is launched, load it explicitly at the
beginning of the application, before importing `ollama_client`.

Example `main.py`:

``` python
from pathlib import Path
from dotenv import load_dotenv

# Load this project's .env file explicitly.
PROJECT_DIR = Path(__file__).resolve().parent
load_dotenv(PROJECT_DIR / ".env")

from ollama_client import connect_ollama


llm = connect_ollama()

print("Local AI chatbot started. Type 'exit' to quit.")

while True:
    user_input = input("\\nYou: ").strip()

    if user_input.lower() in {"exit", "quit"}:
        print("Goodbye!")
        break

    if not user_input:
        continue

    try:
        print("\\nAI: ", end="", flush=True)

        for chunk in llm.stream(user_input):
            print(chunk.content, end="", flush=True)

        print()
    except Exception as error:
        print(f"\\nOllama request failed: {error}")
```

The explicit `load_dotenv()` call happens before importing
`ollama_client`, because the library reads its configuration when
`config.py` is imported.

Run the project:

``` bash
cd ~/Projects/ai-chatbot
source .venv/bin/activate
python main.py
```

## 7. Use different models in different projects

Each project can have its own `.env` file while using the same shared
library.

Example: coding project `.env`:

``` env
OLLAMA_HOST=http://192.168.181.121:11434
OLLAMA_MODEL=qwen2.5-coder:7b
OLLAMA_TEMPERATURE=0.3
```

Example: general chatbot `.env`:

``` env
OLLAMA_HOST=http://192.168.181.121:11434
OLLAMA_MODEL=qwen3:8b
OLLAMA_TEMPERATURE=0.7
```

The model name must exactly match a model installed on the Ollama
server. Check installed models with:

``` bash
curl http://192.168.181.121:11434/api/tags
```

## 8. Library API reference

  -----------------------------------------------------------------------------------------------
  Function                                                    Purpose
  ----------------------------------------------------------- -----------------------------------
  `get_ollama_client(host=None)`                              Creates the official Ollama Python
                                                              client

  `get_available_models(client=None)`                         Lists models installed on the
                                                              configured server

  `select_model(models)`                                      Displays models and asks the user
                                                              to select one

  `get_llm(model=None, host=None, temperature=None)`          Creates a LangChain `ChatOllama`
                                                              instance

  `connect_ollama(model=None, host=None, temperature=None)`   Checks the connection/models and
                                                              returns a ready-to-use LLM
  -----------------------------------------------------------------------------------------------

### Select a model interactively

``` python
from ollama_client import connect_ollama

llm = connect_ollama()
```

### Select a specific model

``` python
from ollama_client import connect_ollama

llm = connect_ollama(model="qwen3:8b")
```

### Override connection settings in code

``` python
from ollama_client import connect_ollama

llm = connect_ollama(
    model="qwen3:8b",
    host="http://192.168.181.121:11434",
    temperature=0.4,
)
```

Explicit arguments take precedence over the corresponding
environment-based defaults.

### Invoke once (non-streaming)

``` python
from ollama_client import connect_ollama

llm = connect_ollama()
response = llm.invoke("Explain how TCP establishes a connection.")
print(response.content)
```

### Stream the response

``` python
from ollama_client import connect_ollama

llm = connect_ollama()

for chunk in llm.stream("Explain how DNS works."):
    print(chunk.content, end="", flush=True)

print()
```

## 9. `.gitignore` and configuration safety

Create a `.gitignore` file in every project:

``` gitignore
.env
.venv/
__pycache__/
*.py[cod]
.pytest_cache/
```

Do not commit `.env` files if they contain private configuration or
credentials. Ollama's standard local API does not provide built-in
authentication, so network access must be controlled using firewall
rules and trusted network boundaries.

You can commit a safe `.env.example` file with placeholder values:

``` env
OLLAMA_HOST=http://YOUR_OLLAMA_SERVER_IP:11434
OLLAMA_MODEL=qwen3:8b
OLLAMA_TEMPERATURE=0.7
```

## 10. Troubleshooting

### Connection refused or timeout

Test the API from Ubuntu:

``` bash
curl -v http://192.168.181.121:11434/api/tags
```

Check Ollama's Windows listener, Windows Firewall, the server IP, and
LAN connectivity.

### Model not found

Check the installed model names:

``` bash
curl http://192.168.181.121:11434/api/tags
```

Use the exact model name in `.env`, including its tag (for example,
`qwen3:8b`).

### `ModuleNotFoundError: No module named 'ollama_client'`

Make sure the correct project virtual environment is active and install
the package into it:

``` bash
source .venv/bin/activate
pip install -e /home/rohan/Python-Libraries
```

### Environment variables are not being applied

Confirm that the project `.env` exists and that
`load_dotenv(PROJECT_DIR / ".env")` runs before importing
`ollama_client`.

You can temporarily inspect the loaded values:

``` python
import os

print("OLLAMA_HOST:", os.getenv("OLLAMA_HOST"))
print("OLLAMA_MODEL:", os.getenv("OLLAMA_MODEL"))
```

Avoid printing sensitive environment variables in production logs.

------------------------------------------------------------------------

## 11. Adding the library to a new project --- quick checklist

1.  Create the project directory.
2.  Create and activate its `.venv`.
3.  Run `pip install -e /home/rohan/Python-Libraries`.
4.  Create the project's `.env` with `OLLAMA_HOST`, `OLLAMA_MODEL`, and
    `OLLAMA_TEMPERATURE`.
5.  Add `.env` and `.venv/` to `.gitignore`.
6.  Load the `.env` explicitly before importing `ollama_client`.
7.  Import `connect_ollama` and create the model instance.
8.  Run the application and verify that it can reach the Ollama server.

## 12. Maintenance

When changing the shared library:

1.  Edit files under `~/Python-Libraries/ollama_client/`.
2.  Test the changes in the library environment or a project
    environment.
3.  Since the package is installed in editable mode, projects using that
    same source directory see the changes immediately.
4.  If dependencies change in `pyproject.toml`, install/update them in
    each project's virtual environment:

``` bash
pip install -e /home/rohan/Python-Libraries
```

Keep this document updated whenever the library's public functions,
configuration variables, or installation process changes.
