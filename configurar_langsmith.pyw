"""Entrada local de la credencial de LangSmith para Community Match."""
import os
from pathlib import Path
import tempfile
from dotenv import dotenv_values
import tkinter as tk
from tkinter import messagebox, simpledialog


def main():
    raiz = tk.Tk()
    raiz.withdraw()
    raiz.attributes("-topmost", True)
    carpeta = Path(os.environ["LOCALAPPDATA"]) / "CommunityMatch"
    clave = simpledialog.askstring("Community Match · LangSmith",
        "Introduce la API key del workspace de LangSmith.\nSe guardará en tu perfil local de Windows.",
        show="*", parent=raiz)
    while clave:
        clave = clave.strip()
        if (clave and not any(c.isspace() for c in clave) and
                clave != dotenv_values(carpeta / "ia.env").get("LLM_API_KEY") and clave.startswith("ls")):
            break
        messagebox.showerror("Community Match", "Se requiere una API key de LangSmith. Revisa su origen.", parent=raiz)
        clave = simpledialog.askstring("Community Match · LangSmith", "API key de LangSmith", show="*", parent=raiz)
    if not clave:
        return
    carpeta.mkdir(exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=carpeta, delete=False) as f:
        f.write(clave)
    os.replace(f.name, carpeta / "langsmith.key")
    messagebox.showinfo("Community Match", "Clave guardada. Ya puedes volver a Codex.", parent=raiz)


if __name__ == "__main__":
    main()
