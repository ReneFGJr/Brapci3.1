import json
import tempfile
import unittest
from pathlib import Path

from tasks import task_7000
from chat.router import resolver


PAGINA_1 = b'''<?xml version="1.0"?><OAI-PMH xmlns="http://www.openarchives.org/OAI/2.0/"><ListRecords><record><header><identifier>oai:ibict:book/10</identifier><datestamp>2026-01-01</datestamp><setSpec>livros</setSpec></header><metadata><oai_dc:dc xmlns:oai_dc="http://www.openarchives.org/OAI/2.0/oai_dc/" xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:title>Obra 1</dc:title><dc:creator>Autora</dc:creator></oai_dc:dc></metadata></record><resumptionToken cursor="0">abc</resumptionToken></ListRecords></OAI-PMH>'''
PAGINA_2 = b'''<?xml version="1.0"?><OAI-PMH xmlns="http://www.openarchives.org/OAI/2.0/"><ListRecords><record><header status="deleted"><identifier>oai:ibict:book/11</identifier><datestamp>2026-01-02</datestamp></header></record><resumptionToken/></ListRecords></OAI-PMH>'''


class Resposta:
    def __init__(self, content):
        self.content = content

    def raise_for_status(self):
        return None


class Sessao:
    def __init__(self):
        self.paginas = [PAGINA_1, PAGINA_2]
        self.params = []

    def get(self, url, params, timeout):
        self.params.append(params)
        return Resposta(self.paginas.pop(0))


class Task7000Test(unittest.TestCase):
    def test_comando_composto_nao_vira_parametro(self):
        codigo, parametros = resolver("oai-pmh editora ibict")
        self.assertEqual(codigo, 7000)
        self.assertEqual(parametros, [])

    def test_coleta_paginada_e_grava_datalake(self):
        with tempfile.TemporaryDirectory() as temp:
            sessao = Sessao()
            resultado = task_7000.harvest(sessao, temp)
            self.assertEqual(resultado["records"], 2)
            self.assertEqual(sessao.params[1]["resumptionToken"], "abc")
            indice = json.loads((Path(temp) / "Editora" / "editora_ibict.json").read_text("utf-8"))
            self.assertEqual(indice["total_records"], 2)
            obra = Path(temp) / "Books" / "oai_ibict_book_10" / "metadata.json"
            self.assertEqual(json.loads(obra.read_text("utf-8"))["metadata"]["oai_dc:dc"]["dc:title"], "Obra 1")


if __name__ == "__main__":
    unittest.main()
