import sqlite3
import unittest
from datetime import date
from io import StringIO
from contextlib import closing
from unittest.mock import Mock, patch

import requests

from chat.router import localizar
from tasks import task_1003 as tarefa


def resposta(status=200, corpo=""):
    return Mock(status_code=status, content=corpo.encode())


def oai(conteudo):
    return resposta(200, f'<OAI-PMH xmlns="http://www.openarchives.org/OAI/2.0/">{conteudo}</OAI-PMH>')


class Links(unittest.TestCase):
    def test_comando(self):
        self.assertEqual(localizar("oai-pmh link check"), 1003)
        self.assertEqual(localizar("oai-pmh harvesting journal 4"), 1002)

    @patch.object(tarefa.requests, "get")
    def test_links_invalidos(self, get):
        for url in (None, "", "ftp://exemplo.org", "https://", "https://a:abc", "sem link"):
            self.assertEqual(tarefa.verificar(url), 590)
        get.assert_not_called()

    @patch.object(tarefa.requests, "get")
    def test_respostas(self, get):
        casos = [
            (requests.Timeout(), 403), (requests.ConnectionError(), 403),
            (resposta(403), 403), (resposta(503), 403), (resposta(404), 404),
            (resposta(200, "<html/>"), 402), (resposta(200, "<xml"), 402),
            (oai("<ListIdentifiers/>"), 402),
            (oai('<error code="badVerb"/>'), 402),
            (oai('<error code="noRecordsMatch"/>'), 200),
            (oai("<ListIdentifiers><header><identifier>oai:test/1</identifier>"
                 "<datestamp>2026-01-01</datestamp></header></ListIdentifiers>"), 200),
        ]
        for retorno, esperado in casos:
            with self.subTest(esperado=esperado):
                get.side_effect = [retorno]
                self.assertEqual(tarefa.verificar("https://example.org/oai?rev=4&verb=Identify"), esperado)
        self.assertEqual(get.call_args.args[0], "https://example.org/oai?rev=4")
        self.assertEqual(get.call_args.kwargs["params"], {"verb": "ListIdentifiers", "metadataPrefix": "oai_dc"})

    @patch.object(tarefa, "verificar")
    def test_atualiza_apenas_ativas(self, verificar):
        with closing(sqlite3.connect(":memory:")) as db:
            db.executescript("""
                ATTACH ':memory:' AS brapci;
                CREATE TABLE brapci.source_source (
                    id_jnl, jnl_name, jnl_url_oai, jnl_active, jnl_historic,
                    jnl_oai_harvesting, jnl_oai_status, jnl_oai_token, update_at
                );
                INSERT INTO brapci.source_source VALUES
                    (1,'A',NULL,1,0,'500','590','t1','20200101'),
                    (2,'B','https://example.org',1,0,'500','100','t2',NULL),
                    (3,'C',NULL,0,0,'500','100','t3',NULL),
                    (4,'D',NULL,1,1,'500','100','t4',NULL);
            """)
            cursor = db.cursor()

            def executar(sql, params=()):
                return cursor.execute(sql.replace("%s", "?").replace("<=>", "IS"), params)

            conexao = Mock(commit=db.commit)
            with patch.object(conexao, "cursor") as criar:
                adaptador = criar.return_value.__enter__.return_value
                adaptador.execute.side_effect = executar
                adaptador.fetchall.side_effect = cursor.fetchall
                adaptador.fetchone.side_effect = cursor.fetchone
                verificar.side_effect = [590, 200]
                tela = StringIO()
                resultado = tarefa.revalidar(conexao, tarefa.Console(file=tela, width=90))
                self.assertIn("Resultado final", tela.getvalue())
                self.assertIn("Total de publicações selecionadas", tela.getvalue())
                self.assertIn("Revista histórica", tela.getvalue())
                self.assertEqual(resultado["status"], {590: 1, 200: 1, 202: 1, 404: 0, 403: 0, 402: 0})
                self.assertEqual(resultado["historicas"], 1)
                self.assertEqual(resultado["total"], 3)
                self.assertEqual(verificar.call_count, 2)
                self.assertEqual(resultado["sucessos"], 1)
                self.assertEqual(resultado["falhas"], 1)
                self.assertEqual(resultado["verificadas"], 2)
                hoje = date.today().strftime("%Y%m%d")
                self.assertEqual(db.execute(
                    "SELECT jnl_oai_harvesting, jnl_oai_status, jnl_oai_token, update_at "
                    "FROM source_source ORDER BY id_jnl"
                ).fetchall(), [("500", "590", "t1", hoje), ("500", "200", "t2", hoje),
                               ("500", "100", "t3", None), ("500", "202", "t4", hoje)])
                db.execute("ALTER TABLE source_source DROP COLUMN jnl_oai_harvesting")
                verificar.side_effect = [590, 404]
                self.assertEqual(tarefa.revalidar(conexao)["campo"], "jnl_oai_status")
                self.assertEqual(db.execute("SELECT jnl_oai_status FROM source_source "
                                            "WHERE id_jnl = 2").fetchone(), ("404",))
