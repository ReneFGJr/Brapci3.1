
#!/usr/bin/env python3

import sys
import os
import time
import re
import zipfile
import tempfile

from pathlib import Path
from io import BytesIO
from zeep import Client
from zeep.exceptions import Fault
from zeep.transports import Transport
from requests import Session


# =========================================================
# CONFIGURAÇÕES
# =========================================================

BASE_DIR = Path(__file__).resolve().parent

LATTES_DIR = BASE_DIR.parent / "_lattes"

WSDL_URL = (
    "http://servicosweb.cnpq.br/"
    "srvcurriculo/WSCurriculo?wsdl"
)

CACHE_DIAS = 30
CACHE_TEMPO = CACHE_DIAS * 86400

SOAP_TIMEOUT = 120


# =========================================================
# VALIDAÇÃO DO ARQUIVO ZIP
# =========================================================

def validar_zip(conteudo):

    try:
        with zipfile.ZipFile(BytesIO(conteudo)) as arquivo:
            return bool(arquivo.namelist()) and arquivo.testzip() is None

    except (zipfile.BadZipFile, RuntimeError):
        return False


# =========================================================
# EXTRAÇÃO DO CURRÍCULO LATTES
# =========================================================

def get_file(id_lattes):

    # Valida o ID Lattes
    if not re.fullmatch(r"[0-9]{16}", id_lattes):
        raise ValueError("O ID Lattes deve possuir 16 dígitos.")

    # Define o nome do arquivo
    filename = f"lattes_{id_lattes}.zip"
    arquivo = LATTES_DIR / filename

    # Cria o diretório, caso não exista
    LATTES_DIR.mkdir(
        parents=True,
        exist_ok=True,
        mode=0o750
    )

    print(f"[INFO] ID Lattes: {id_lattes}")
    print(f"[INFO] Destino: {arquivo}")

    # =====================================================
    # VERIFICA CACHE
    # =====================================================

    if arquivo.is_file():

        idade = time.time() - arquivo.stat().st_mtime
        dias = int(idade / 86400)

        if idade < CACHE_TEMPO and zipfile.is_zipfile(arquivo):

            print("[CACHE] Arquivo já existente.")
            print(f"[CACHE] Atualizado há {dias} dia(s).")

            return arquivo

        print("[INFO] Cache expirado ou inválido.")

    # =====================================================
    # CONSULTA SOAP
    # =====================================================

    print("[SOAP] Conectando ao servidor CNPq...")

    with Session() as session:

        transport = Transport(
            session=session,
            timeout=30,
            operation_timeout=SOAP_TIMEOUT
        )

        client = Client(
            wsdl=WSDL_URL,
            transport=transport
        )

        print("[SOAP] Solicitando currículo...")

        response = client.service.getCurriculoCompactado(
            id_lattes
        )

    if not response:
        raise RuntimeError("Resposta vazia do servidor CNPq.")

    if not isinstance(response, (bytes, bytearray)):
        raise RuntimeError("Formato inesperado na resposta SOAP.")

    # =====================================================
    # VALIDAÇÃO
    # =====================================================

    print("[ZIP] Validando arquivo recebido...")

    if not validar_zip(response):
        raise RuntimeError("O arquivo recebido não é um ZIP válido.")

    # =====================================================
    # GRAVAÇÃO ATÔMICA DO ARQUIVO
    # =====================================================

    temporario = None

    try:

        with tempfile.NamedTemporaryFile(
            dir=LATTES_DIR,
            suffix=".tmp",
            delete=False
        ) as temp:

            temporario = Path(temp.name)
            temp.write(response)

        os.replace(temporario, arquivo)

    finally:

        if temporario and temporario.exists():
            temporario.unlink()

    tamanho = arquivo.stat().st_size / 1024

    print("[OK] Currículo extraído com sucesso.")
    print(f"[OK] Arquivo: {arquivo}")
    print(f"[OK] Tamanho: {tamanho:.2f} KB")

    return arquivo


# =========================================================
# EXECUÇÃO PRINCIPAL
# =========================================================

def main():

    if len(sys.argv) != 2:

        print("Uso: python3 app.py <ID_LATTES>")
        print("Exemplo: python3 app.py 5900345665779424")

        return 1

    id_lattes = sys.argv[1]

    try:

        get_file(id_lattes)

        return 0

    except Fault as e:

        print(f"[SOAP_ERROR] {e}", file=sys.stderr)

        return 2

    except Exception as e:

        print(f"[ERROR] {e}", file=sys.stderr)

        return 3


if __name__ == "__main__":
    sys.exit(main())
