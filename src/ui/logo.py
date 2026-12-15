"""LOGO DA UFT · assets/logo_uft.png. Sem ela, usa um ícone preto do Material Symbols."""

import base64
import os

from src.config import CAMINHO_LOGO

LOGO_B64 = None
if os.path.isfile(CAMINHO_LOGO):
    with open(CAMINHO_LOGO, "rb") as arquivo_logo:
        LOGO_B64 = base64.b64encode(arquivo_logo.read()).decode()


def selo_logo(altura_px: int) -> str:
    """Logo da UFT sobre um selo branco arredondado (fica nítida no fundo azul)."""
    if not LOGO_B64:
        return (
            f'<div style="font-size:{altura_px * 0.6:.0f}px;background:#fff;color:#000;border-radius:50%;'
            f'width:{altura_px}px;height:{altura_px}px;display:flex;align-items:center;justify-content:center;">'
            '<span class="material-symbols-outlined uft-material-icon" aria-hidden="true">analytics</span>'
            '</div>'
        )
    return (
        f'<div style="background:white;border-radius:{altura_px * 0.18:.0f}px;padding:{altura_px * 0.1:.0f}px;'
        f'display:flex;align-items:center;justify-content:center;flex-shrink:0;'
        f'box-shadow:0 4px 14px rgba(0,0,0,0.18);">'
        f'<img src="data:image/png;base64,{LOGO_B64}" alt="Logo UFT" '
        f'style="height:{altura_px}px;width:auto;display:block;"></div>'
    )
