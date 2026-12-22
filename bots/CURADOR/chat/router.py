import json
import shlex
from pathlib import Path

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "intents.json"


def carregar_intents():
    try:
        with open(DATA_PATH, encoding="utf8") as f:
            return json.load(f)
    except Exception:
        with open("data/intents.json", encoding="utf8") as f:
            return json.load(f)


INTENTS = carregar_intents()


def resolver(texto):
    """Retorna o código da tarefa e somente os argumentos após o comando."""

    texto = texto.strip()
    texto_normalizado = texto.lower()

    if not texto_normalizado:
        return None, []

    partes = shlex.split(texto)
    if len(partes) == 1 and partes[0].isdigit():
        return int(partes[0]), []

    intents = carregar_intents()

    # 1. Correspondência exata com o texto completo ou prefixo com parâmetros
    correspondencias = []
    for codigo, intent in intents.items():
        for pattern in intent.get("patterns", []):
            p = pattern.lower().strip()
            if texto_normalizado == p or texto_normalizado.startswith(p + " "):
                correspondencias.append((len(shlex.split(p)), int(codigo.strip())))

    if correspondencias:
        palavras_comando, codigo = max(correspondencias, key=lambda item: item[0])
        return codigo, partes[palavras_comando:]

    # 2. Correspondência pela primeira palavra
    comando = partes[0].lower()

    for codigo, intent in intents.items():
        for pattern in intent.get("patterns", []):
            p = pattern.lower().strip()
            if comando == p:
                return int(codigo.strip()), partes[1:]

    return None, []


def localizar(texto):
    codigo, _ = resolver(texto)
    return codigo
