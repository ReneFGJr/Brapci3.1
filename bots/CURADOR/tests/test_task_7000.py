import json
import tempfile
import unittest
from pathlib import Path

from tasks import task_7000
from chat.router import resolver


PAGINA_1 = '''<?xml version="1.0"?><OAI-PMH xmlns="http://www.openarchives.org/OAI/2.0/"><ListRecords><record><header><identifier>oai:ibict:book/10</identifier><datestamp>2026-01-01</datestamp><setSpec>livros</setSpec></header><metadata><oai_dc:dc xmlns:oai_dc="http://www.openarchives.org/OAI/2.0/oai_dc/" xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:title xml:lang="pt-BR">Obra 1</dc:title><dc:title xml:lang="en-US">Work 1</dc:title><dc:creator>Lansoni Wey Berti, Ilemar Christina; Instituto Brasileiro de Informação em Ciência e Tecnologia (Ibict)</dc:creator><dc:subject xml:lang="pt-BR">Ciência da Informação</dc:subject><dc:date>2026-01-01</dc:date><dc:publisher xml:lang="pt-BR">Editora Ibict</dc:publisher><dc:identifier>https://editora.example/book/10</dc:identifier></oai_dc:dc></metadata></record><resumptionToken cursor="0">abc</resumptionToken></ListRecords></OAI-PMH>'''.encode("utf-8")
PAGINA_2 = b'''<?xml version="1.0"?><OAI-PMH xmlns="http://www.openarchives.org/OAI/2.0/"><ListRecords><record><header status="deleted"><identifier>oai:ibict:book/11</identifier><datestamp>2026-01-02</datestamp></header></record><resumptionToken/></ListRecords></OAI-PMH>'''
PAGINA_OBRA = '''<html><body><div class="item chapters"><ul><li>
<div class="title">Capítulo principal<div class="subtitle">um subtítulo</div></div>
<div class="authors">Ilemar Christina Lansoni Wey Berti, Ricardo Medeiros Pimenta</div>
<a class="cmp_download_link" href="/index.php/edibict/catalog/view/10/20/30">PDF</a>
</li></ul></div></body></html>'''.encode("utf-8")


class Resposta:
    def __init__(self, content):
        self.content = content

    def raise_for_status(self):
        return None


class Sessao:
    def __init__(self):
        self.paginas = [PAGINA_1, PAGINA_2]
        self.params = []

    def get(self, url, params=None, timeout=None):
        self.params.append(params)
        if "/catalog/book/" in url:
            return Resposta(PAGINA_OBRA)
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
            self.assertEqual(resultado["records"], 1)
            self.assertEqual(resultado["ignored_deleted_records"], 1)
            requisicoes_oai = [params for params in sessao.params if params is not None]
            self.assertEqual(requisicoes_oai[1]["resumptionToken"], "abc")
            indice = json.loads((Path(temp) / "Editora" / "editora_ibict.json").read_text("utf-8"))
            self.assertEqual(indice["total_records"], 1)
            obra = Path(temp) / "Books" / "oai_ibict_book_10" / "metadata.json"
            dados = json.loads(obra.read_text("utf-8"))
            publicacao = dados["publication"]
            self.assertEqual(publicacao["titulo"]["pt-BR"], ["Obra 1"])
            self.assertEqual(publicacao["titulo"]["en-US"], ["Work 1"])
            self.assertEqual(publicacao["assunto"]["pt-BR"], ["Ciência da Informação"])
            self.assertEqual(publicacao["data_publicacao"], "2026-01-01")
            self.assertEqual(publicacao["editora"], "Editora Ibict")
            self.assertEqual(publicacao["id_obra"], "10")
            self.assertEqual(publicacao["id_oai"], "oai:ibict:book/10")
            self.assertEqual(publicacao["link_fonte"], "https://editora.example/book/10")
            self.assertEqual(publicacao["autores"], ["Ilemar Christina Lansoni Wey Berti"])
            self.assertEqual(publicacao["capitulos"], [{
                "titulo": "Capítulo principal",
                "subtitulo": "um subtítulo",
                "link_pdf": "https://editora.example/index.php/edibict/catalog/download/10/20/30",
                "link_visualizacao": "https://editora.example/index.php/edibict/catalog/view/10/20/30",
                "titulo_completo": "Capítulo principal: um subtítulo",
                "autores": ["Ilemar Christina Lansoni Wey Berti", "Ricardo Medeiros Pimenta"],
            }])
            processado = Path(temp) / "Books" / "oai_ibict_book_10" / "metadata_process.json"
            self.assertEqual(json.loads(processado.read_text("utf-8")), publicacao)
            removida = Path(temp) / "Books" / "oai_ibict_book_11" / "metadata.json"
            self.assertFalse(removida.exists())
            removida_processada = Path(temp) / "Books" / "oai_ibict_book_11" / "metadata_process.json"
            self.assertFalse(removida_processada.exists())


if __name__ == "__main__":
    unittest.main()
