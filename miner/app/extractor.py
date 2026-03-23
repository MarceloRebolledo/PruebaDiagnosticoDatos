import ast
import logging
import re
from typing import List

from shared.word_utils import flatten_identifiers

LOGGER = logging.getLogger(__name__)

JAVA_METHOD_RE = re.compile(
    r"""
    (?:
        public|protected|private|static|final|native|synchronized|
        abstract|default|strictfp
        |\s
    )+
    (?:<[^>]+>\s+)?
    [A-Za-z_$][\w<>\[\],?.\s]*?
    \s+
    ([a-zA-Z_$][\w$]*)
    \s*
    \(
        [^;{}()]*
        (?:\([^()]*\)[^;{}()]*)*
    \)
    \s*
    (?:throws\s+[A-Za-z0-9_.,\s]+)?
    \s*
    [{;]
    """,
    re.VERBOSE | re.MULTILINE,
)


class PythonFunctionCollector(ast.NodeVisitor):
    def __init__(self) -> None:
        self.names: List[str] = []

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        self.names.append(node.name)
        self.generic_visit(node)

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        self.names.append(node.name)
        self.generic_visit(node)


def extract_python_words(source: str) -> List[str]:
    try:
        tree = ast.parse(source)
    except SyntaxError:
        LOGGER.debug("Skipping Python file with syntax error")
        return []

    collector = PythonFunctionCollector()
    collector.visit(tree)
    return flatten_identifiers(collector.names)


def extract_java_words(source: str) -> List[str]:
    method_names = [match.group(1) for match in JAVA_METHOD_RE.finditer(source)]
    return flatten_identifiers(method_names)


def extract_words(path: str, source: str) -> List[str]:
    lowered = path.lower()
    if lowered.endswith(".py"):
        return extract_python_words(source)
    if lowered.endswith(".java"):
        return extract_java_words(source)
    return []
