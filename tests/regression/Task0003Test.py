"""Executar: python tests/regression/Task0003Test.py."""
import importlib.util
import io
from pathlib import Path
import re
import sys
import tempfile
import unittest
from unittest.mock import patch
from rich.console import Console


ROOT = Path(__file__).resolve().parents[2]
CURADOR_DIR = ROOT / "bots" / "CURADOR"
sys.path.insert(0, str(CURADOR_DIR))
SPEC = importlib.util.spec_from_file_location(
    "task_0003",
    ROOT / "bots" / "CURADOR" / "tasks" / "task_0003.py",
)
task = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(task)


class Task0003Test(unittest.TestCase):
    def setUp(self):
        task.LAST_WORK_ID = None

    def test_builds_repository_path_for_work_id(self):
        path = task.caminho_markdown(482494, Path("repository"))
        self.assertEqual(
            path,
            Path("repository/00/48/24/94/work_00482494#00000.md"),
        )

    def test_prompts_for_missing_id_and_remembers_it(self):
        with patch.object(task.console, "input", return_value="482494") as prompt:
            identifier = task._obter_id([], silent=False)
        self.assertEqual(identifier, 482494)
        self.assertEqual(task.LAST_WORK_ID, 482494)
        prompt.assert_called_once()

    def test_reuses_remembered_id_when_prompt_is_left_blank(self):
        task.LAST_WORK_ID = 482494
        with patch.object(task.console, "input", return_value=""):
            self.assertEqual(task._obter_id([], silent=False), 482494)

    def test_silent_call_requires_an_explicit_id(self):
        with self.assertRaisesRegex(ValueError, "Informe o ID"):
            task._obter_id([], silent=True)

    def test_silent_work_command_returns_markdown(self):
        with tempfile.TemporaryDirectory() as temp:
            repository = Path(temp)
            path = task.caminho_markdown(482494, repository)
            path.parent.mkdir(parents=True)
            path.write_text("# Work\n", encoding="utf-8")
            with patch.object(task, "REPOSITORY_DIR", repository):
                result = task.run(["edit", "482494"], silent=True)
        self.assertTrue(result["success"])
        self.assertEqual(result["mode"], "edit")
        self.assertEqual(result["markdown"], "# Work\n")

    def test_editor_saves_a_changed_markdown_line(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "work.md"
            path.write_text("# Original\n", encoding="utf-8")
            teclas = [
                "down", "down", "enter",
                "down", "down", "down", "down", "down", "enter",
                "down", "down", "enter",
            ]
            with patch.object(task, "_mostrar_painel"), patch.object(
                task, "ler_tecla", side_effect=teclas
            ), patch.object(task.console, "input", side_effect=["1", "# Atualizado"]):
                task._editar(path, "# Original\n", modo="edit")
            self.assertEqual(path.read_text(encoding="utf-8"), "# Atualizado\n")

    def test_editor_removes_all_image_marker_lines(self):
        conteudo = "antes\n<!--image -->\ntexto <!--image--> adicional\nfim\n"
        teclas = ["down"] * 5 + [
            "enter", "down", "down", "enter", "down", "down", "enter"
        ]
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "work.md"
            path.write_text(conteudo, encoding="utf-8")
            with patch.object(task, "_mostrar_painel"), patch.object(
                task, "ler_tecla", side_effect=teclas
            ):
                task._editar(path, conteudo, modo="edit")
            self.assertEqual(path.read_text(encoding="utf-8"), "antes\nfim\n")

    def test_editor_lists_and_confirms_duplicate_line_removal(self):
        conteudo = "linha A\n\nlinha B\nlinha A\n \nlinha B\nlinha A\n"
        teclas = ["down"] * 6 + ["enter", "down", "enter", "down", "down", "enter"]
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "work.md"
            path.write_text(conteudo, encoding="utf-8")
            with patch.object(task, "_mostrar_painel"), patch.object(
                task, "ler_tecla", side_effect=teclas
            ), patch.object(task.console, "input", return_value="s"):
                task._editar(path, conteudo, modo="edit")
            self.assertEqual(path.read_text(encoding="utf-8"), "linha A\n\nlinha B\n \n")

    def test_duplicate_line_removal_can_be_cancelled(self):
        conteudo = "linha A\nlinha A\n"
        teclas = ["down"] * 6 + ["enter", "down", "down", "down", "enter"]
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "work.md"
            path.write_text(conteudo, encoding="utf-8")
            with patch.object(task, "_mostrar_painel"), patch.object(
                task, "ler_tecla", side_effect=teclas
            ), patch.object(task.console, "input", return_value="n"):
                task._editar(path, conteudo, modo="edit")
            self.assertEqual(path.read_text(encoding="utf-8"), conteudo)

    def test_duplicate_line_candidates_preserve_blank_lines(self):
        linhas = ["A", "", "B", "A", " ", "B"]
        restantes, repeticoes = task.remover_linhas_repetidas(linhas)
        self.assertEqual(restantes, ["A", "", "B", " "])
        self.assertEqual(
            repeticoes,
            [(1, 4, "A"), (3, 6, "B")],
        )

    def test_duplicate_line_candidates_ignore_source_lines(self):
        linhas = ["Fonte: elaboração própria", "Fonte: elaboração própria", "Título", "Título"]
        restantes, repeticoes = task.remover_linhas_repetidas(linhas)
        self.assertEqual(
            restantes,
            ["Fonte: elaboração própria", "Fonte: elaboração própria", "Título"],
        )
        self.assertEqual(repeticoes, [(3, 4, "Título")])

    def test_editor_renders_markdown_and_submenu_side_by_side(self):
        output = io.StringIO()
        with patch.object(
            task,
            "console",
            Console(file=output, width=100, force_terminal=True, color_system="standard"),
        ):
            task._mostrar_painel(
                Path("work_00482494#00000.md"),
                ["# Titulo do trabalho"] + [f"linha {numero}" for numero in range(1, 35)],
                0,
                "Edição",
                task._opcoes_menu(editando=True),
                2,
            )
        rendered = output.getvalue()
        plain = re.sub(r"\x1b\[[0-?]*[ -/]*[@-~]", "", rendered)
        self.assertIn("Titulo do trabalho", plain)
        self.assertIn("Editar linha", plain)
        self.assertIn("Excluir linhas", plain)
        self.assertIn("repetidas", plain)
        self.assertIn("<!--image -->", plain)
        self.assertIn("Salvar", plain)
        self.assertIn("Escolha:", plain)
        self.assertIn("\x1b[34m# Titulo do trabalho", rendered)
        panel_line = next(line for line in plain.splitlines() if "Markdown" in line and "Work" in line)
        self.assertLess(panel_line.index("Work"), panel_line.index("Markdown"))
        self.assertIn("linha 29", plain)
        self.assertNotIn("linha 30", plain)
        self.assertLessEqual(len(plain.splitlines()), 38)

    def test_remover_linhas_image_accepts_marker_spacing(self):
        linhas = [
            "texto preservado",
            "<!--image -->",
            "<!--image-->",
            "texto <!-- image --> extra",
        ]
        restantes, removidas = task.remover_linhas_image(linhas)
        self.assertEqual(restantes, ["texto preservado"])
        self.assertEqual(removidas, 3)

    def test_work_commands_route_to_task_0003(self):
        from chat.router import localizar

        self.assertEqual(localizar("work edit 482494"), 3)
        self.assertEqual(localizar("work"), 3)

    def test_saves_utf8_markdown_and_preserves_final_newline(self):
        path = ROOT / "tests" / "regression" / "task_0003_tmp.md"
        try:
            task.salvar_markdown(path, ["# Título", "Texto"], True)
            self.assertEqual(path.read_text(encoding="utf-8"), "# Título\nTexto\n")
        finally:
            path.unlink(missing_ok=True)


if __name__ == "__main__":
    unittest.main()
