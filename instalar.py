# -*- coding: utf-8 -*-
"""
Screen Click Capture (scc) — instalador local (sem venv, sem .exe, sem admin).

Baixa as dependências para a pasta local `deps/` ao lado deste arquivo,
usando o `pip` do Python que você já tem instalado. Depois é só dar
duplo-clique em `run.pyw`.

Por que isso evita o SmartScreen/Defender "exacerbado"?
  - Nada de .exe desconhecido: roda com o python.exe que já está na
    máquina (reputação Microsoft/Python).
  - As libs vêm do PyPI (reputação estabelecida) e ficam em pasta local.
  - Sem certificado de assinatura, sem admin.

Uso (uma única vez):
    python instalar.py
Depois, para usar:
    duplo-clique em run.pyw
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

# Dependências de runtime do scc (leves — sem opencv/numpy).
DEPS = [
    "pynput>=1.7.6",
    "mss>=9.0",
]

ROOT = Path(__file__).resolve().parent
DEPS_DIR = ROOT / "deps"


def _banner(msg: str) -> None:
    print("\n" + "=" * 60)
    print(msg)
    print("=" * 60)


def _check_python() -> None:
    ver = sys.version_info
    if ver < (3, 10):
        sys.exit(
            f"Python {ver.major}.{ver.minor} detectado. O scc requer "
            "Python >= 3.10.\n"
            "Baixe em https://www.python.org/downloads/ (marque "
            '"Add python.exe to PATH" na instalação).'
        )
    print(f"OK: Python {ver.major}.{ver.minor}.{ver.micro}")


def main() -> int:
    _banner("Screen Click Capture (scc) — instalador local")
    print(f"Raiz do projeto : {ROOT}")
    print(f"Pasta das libs  : {DEPS_DIR}")
    _check_python()

    try:
        subprocess.run(
            [sys.executable, "-m", "pip", "--version"],
            check=True,
            stdout=subprocess.DEVNULL,
        )
    except (subprocess.CalledProcessError, FileNotFoundError):
        sys.exit(
            "O módulo 'pip' não está disponível no Python atual.\n"
            "Reinstale o Python marcando 'pip' / ou rode:  python -m ensurepip"
        )

    DEPS_DIR.mkdir(exist_ok=True)
    _banner("Instalando dependências (rápido — só pynput + mss)")
    cmd = [
        sys.executable, "-m", "pip", "install",
        "--target", str(DEPS_DIR), "--upgrade", *DEPS,
    ]
    print("$ " + " ".join(cmd))
    ret = subprocess.call(cmd)
    if ret != 0:
        sys.exit(
            "\nA instalação falhou (código "
            f"{ret}).\n"
            "Causas comuns: sem internet, proxy corporativo bloqueando o "
            "PyPI, ou Python incompleto.\nTente de novo, ou verifique a rede."
        )

    _banner("Validando")
    probe = (
        "import sys; sys.path.insert(0, r'{deps}'); "
        "sys.path.insert(0, r'{src}'); "
        "import pynput, mss, tkinter; "
        "print('  OK: todas as dependências importam.')"
    ).format(deps=DEPS_DIR, src=ROOT / "src")
    ret = subprocess.call([sys.executable, "-c", probe])
    if ret != 0:
        print("\nAVISO: validação de imports falhou. Rode de novo: "
              "python instalar.py")
        return 1

    _banner("TUDO PRONTO!")
    print("Para usar o Screen Click Capture:")
    print("   • Dê DUPLO-CLIQUE em  run.pyw   (na raiz do projeto)")
    print("   • ou rode:            python run.pyw")
    print("\nF9 inicia/para a gravação. Cada clique salva um PNG em "
          "capturas/<sessão>/.")
    print("\nNenhum .exe foi criado — não há nada para o SmartScreen "
          "bloquear.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
