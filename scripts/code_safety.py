# -*- coding: utf-8 -*-
"""AI生成BlenderコードのAST安全検査。

許可するimportは edu_lib と math のみ。ファイル操作・外部通信・
動的実行につながる名前や属性アクセスを検出する。
これは多層防御の一層であり、サンドボックスではない。
実行前には人によるコード確認も行うこと（docs/safety_checklist.md）。
"""
import ast
import sys
from pathlib import Path

ALLOWED_IMPORTS = {"edu_lib", "math"}
FORBIDDEN_NAMES = {
    "open", "eval", "exec", "compile", "__import__", "input",
    "globals", "locals", "vars", "getattr", "setattr", "delattr",
}
FORBIDDEN_ATTRS = {
    "system", "popen", "remove", "unlink", "rmtree", "move",
    "urlopen", "request", "socket", "subprocess",
}


def check_code(source, filename="<generated>"):
    """問題の一覧（文字列）を返す。空なら検査合格。"""
    problems = []
    try:
        tree = ast.parse(source, filename=filename)
    except SyntaxError as exc:
        return ["構文エラー: {}行目 {}".format(exc.lineno, exc.msg)]
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                root = alias.name.split(".")[0]
                if root not in ALLOWED_IMPORTS:
                    problems.append(
                        "{}行目: 許可されていないimport: {}".format(
                            node.lineno, alias.name))
        elif isinstance(node, ast.ImportFrom):
            root = (node.module or "").split(".")[0]
            if root not in ALLOWED_IMPORTS:
                problems.append(
                    "{}行目: 許可されていないimport: from {}".format(
                        node.lineno, node.module))
        elif isinstance(node, ast.Name) and node.id in FORBIDDEN_NAMES:
            problems.append(
                "{}行目: 使用禁止の名前: {}".format(node.lineno, node.id))
        elif isinstance(node, ast.Attribute):
            if node.attr.startswith("__"):
                problems.append(
                    "{}行目: ダンダー属性へのアクセス禁止: {}".format(
                        node.lineno, node.attr))
            elif node.attr in FORBIDDEN_ATTRS:
                problems.append(
                    "{}行目: 使用禁止の属性: {}".format(node.lineno, node.attr))
    return problems


def check_file(path):
    return check_code(Path(path).read_text(encoding="utf-8"), str(path))


def main(argv=None):
    paths = argv if argv is not None else sys.argv[1:]
    if not paths:
        print("使い方: python scripts/code_safety.py <生成コード.py> [...]")
        return 2
    failed = False
    for path in paths:
        problems = check_file(path)
        if problems:
            failed = True
            print("{}: 不合格".format(path))
            for problem in problems:
                print("  " + problem)
        else:
            print("{}: 合格".format(path))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
