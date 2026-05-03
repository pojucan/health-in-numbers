from pathlib import Path

def find_project_root(marker="health-in-numbers"):
    path = Path().resolve()
    for parent in [path] + list(path.parents):
        if parent.name == marker:
            return parent
    raise ValueError("Raiz não encontrada")