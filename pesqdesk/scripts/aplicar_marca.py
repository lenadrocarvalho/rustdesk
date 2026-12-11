#!/usr/bin/env python3
"""
Aplica a identidade do PesqDesk (Pesqueira Contabilidade) sobre o código-fonte do RustDesk.

Uso (a partir da raiz do repositório):
    python pesqdesk/scripts/aplicar_marca.py              # aplica as alterações
    python pesqdesk/scripts/aplicar_marca.py --verificar  # só confere, não altera nada

Princípios:
  * Alterações mínimas e cirúrgicas: nome, metadados, ícones, logotipo e servidor padrão.
    Nada do núcleo de conexão, criptografia ou autorização é tocado.
  * Idempotente: rodar duas vezes não duplica nada.
  * Falha explícita: se o RustDesk mudar um trecho esperado (ex.: numa versão nova), o script
    para e diz qual arquivo/trecho revisar, em vez de gerar um build pela metade.
  * Avisos de copyright e licença do RustDesk são preservados (exigência da AGPL-3.0).

Somente biblioteca padrão do Python 3.8+ (roda no runner do GitHub Actions sem instalar nada).
"""
from __future__ import annotations

import argparse
import configparser
import re
import shutil
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
PESQDESK = RAIZ / "pesqdesk"
GERADOS = PESQDESK / "marca" / "gerados"
CONFIG_SERVIDOR = PESQDESK / "config" / "servidor.ini"

# ----------------------------------------------------------------------------
# Identidade
# ----------------------------------------------------------------------------
NOME_APP = "PesqDesk"            # 8 caracteres, como "RustDesk" (bom para nomes curtos 8.3 do MSI)
DESCRICAO = "PesqDesk - Acesso Remoto"
EMPRESA = "Pesqueira Contabilidade"
NOME_INSTALADOR = "PesqDesk_Setup.exe"
AVISO_MODIFICACAO = (
    " PesqDesk: personalizacao por Pesqueira Contabilidade, "
    "distribuido sob a AGPL-3.0."
)

# Ícones/logotipos: origem em pesqdesk/marca/gerados -> destino no código-fonte
ARQUIVOS_MARCA = {
    "icone.ico": ["res/icon.ico", "flutter/windows/runner/resources/app_icon.ico"],
    "icone-bandeja.ico": ["res/tray-icon.ico"],
    "icone-32.png": ["res/32x32.png"],
    "icone-64.png": ["res/64x64.png"],
    "icone-128.png": ["res/128x128.png"],
    "icone-256.png": ["res/128x128@2x.png", "res/icon.png", "flutter/assets/icon.png"],
    "icone.svg": ["flutter/assets/icon.svg"],
    # A interface Flutter carrega assets/logo*.png automaticamente quando existem (máx. 300x60).
    "logotipo.png": ["flutter/assets/logo.png", "flutter/assets/logo_light.png"],
    "logotipo-escuro.png": ["flutter/assets/logo_dark.png"],
}

RE_HOST = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9.-]{0,251}[A-Za-z0-9])?(?::\d{1,5})?$")
RE_CHAVE = re.compile(r"^[A-Za-z0-9+/]{43}=$")


class ErroMarca(Exception):
    pass


class Alteracoes:
    def __init__(self, verificar: bool):
        self.verificar = verificar
        self.pendentes: list[str] = []
        self.aplicadas: list[str] = []

    def substituir(self, rel: str, antigo: str, novo: str, descricao: str) -> None:
        """Troca `antigo` por `novo` em `rel`; exige exatamente uma ocorrência de um dos dois."""
        caminho = RAIZ / rel
        with open(caminho, encoding="utf-8", newline="") as f:  # preserva LF/CRLF do arquivo
            texto = f.read()
        if "\r\n" in texto:  # checkout com core.autocrlf=true (padrão do Git no Windows)
            antigo, novo = antigo.replace("\n", "\r\n"), novo.replace("\n", "\r\n")
        if novo in texto:
            return  # já aplicado
        n = texto.count(antigo)
        if n != 1:
            raise ErroMarca(
                f"{rel}: esperado 1 ocorrência do trecho para '{descricao}', encontrado {n}.\n"
                f"  Trecho: {antigo!r}\n"
                "  O RustDesk provavelmente mudou este arquivo; revise o trecho em aplicar_marca.py."
            )
        if self.verificar:
            self.pendentes.append(f"{rel}: {descricao}")
            return
        caminho.write_text(texto.replace(antigo, novo), encoding="utf-8", newline="")
        self.aplicadas.append(f"{rel}: {descricao}")

    def copiar(self, origem: Path, rel_destino: str) -> None:
        destino = RAIZ / rel_destino
        if not origem.is_file():
            raise ErroMarca(f"Arquivo de marca ausente: {origem} (rode pesqdesk/scripts/gerar-icones.ps1)")
        if destino.is_file() and destino.read_bytes() == origem.read_bytes():
            return
        if self.verificar:
            self.pendentes.append(f"{rel_destino}: substituir por {origem.name}")
            return
        destino.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(origem, destino)
        self.aplicadas.append(f"{rel_destino}: <- {origem.name}")


def ler_servidor() -> dict[str, str]:
    cp = configparser.ConfigParser(inline_comment_prefixes=(";", "#"))
    if not cp.read(CONFIG_SERVIDOR, encoding="utf-8"):
        raise ErroMarca(f"Arquivo não encontrado: {CONFIG_SERVIDOR}")
    s = cp["servidor"] if cp.has_section("servidor") else {}
    cfg = {k: (s.get(k, "") or "").strip() for k in ("id_server", "relay_server", "chave_publica")}

    if not cfg["id_server"]:
        if cfg["relay_server"] or cfg["chave_publica"]:
            raise ErroMarca("servidor.ini: relay_server/chave_publica preenchidos, mas id_server vazio.")
        return cfg
    for campo in ("id_server", "relay_server"):
        if cfg[campo] and not RE_HOST.match(cfg[campo]):
            raise ErroMarca(f"servidor.ini: {campo} inválido: {cfg[campo]!r} (use host ou host:porta, sem http://)")
    if not RE_CHAVE.match(cfg["chave_publica"]):
        raise ErroMarca(
            "servidor.ini: chave_publica ausente ou inválida. Use o conteúdo de id_ed25519.pub "
            "(44 caracteres base64 terminando em '='). Nunca a chave privada."
        )
    return cfg


def aplicar(verificar: bool) -> Alteracoes:
    a = Alteracoes(verificar)
    cfg_rs = "libs/hbb_common/src/config.rs"

    # 1. Nome do aplicativo. Define janelas, serviço do Windows, pasta de instalação
    #    (C:\Program Files\PesqDesk\PesqDesk.exe), pasta de configuração (%AppData%\PesqDesk),
    #    atalhos e a entrada em "Aplicativos instalados". Como o nome difere de "RustDesk", o
    #    RustDesk trata o app como cliente personalizado e desliga a autoatualização que
    #    baixaria o RustDesk oficial por cima do PesqDesk.
    a.substituir(cfg_rs,
                 'APP_NAME: RwLock<String> = RwLock::new("RustDesk".to_owned());',
                 f'APP_NAME: RwLock<String> = RwLock::new("{NOME_APP}".to_owned());',
                 "nome do aplicativo")

    # 2. Servidor próprio (somente se configurado em pesqdesk/config/servidor.ini)
    srv = ler_servidor()
    if srv["id_server"]:
        a.substituir(cfg_rs,
                     'pub const RENDEZVOUS_SERVERS: &[&str] = &["rs-ny.rustdesk.com"];',
                     f'pub const RENDEZVOUS_SERVERS: &[&str] = &["{srv["id_server"]}"];',
                     "ID Server (hbbs) padrão")
        a.substituir(cfg_rs,
                     'pub const RS_PUB_KEY: &str = "OeVuKk5nlHiXp+APNn0Y3pC1Iwpwn44JGqrQCsWqmBw=";',
                     f'pub const RS_PUB_KEY: &str = "{srv["chave_publica"]}";',
                     "chave pública do servidor")
        if srv["relay_server"]:
            a.substituir(cfg_rs,
                         "pub static ref DEFAULT_SETTINGS: RwLock<HashMap<String, String>> = Default::default();",
                         "pub static ref DEFAULT_SETTINGS: RwLock<HashMap<String, String>> = "
                         f'RwLock::new(HashMap::from([("relay-server".to_owned(), "{srv["relay_server"]}".to_owned())]));',
                         "Relay Server (hbbr) padrão")

    # 3. Título fixo "RustDesk" na barra de abas da janela principal
    a.substituir("flutter/lib/desktop/widgets/tabbar_widget.dart",
                 'child: const Text(\n                              "RustDesk",',
                 'child: Text(\n                              bind.mainGetAppNameSync(),',
                 "título da barra de abas")

    # 4. Metadados dos executáveis (Propriedades > Detalhes no Windows)
    rc = "flutter/windows/runner/Runner.rc"
    a.substituir(rc, 'VALUE "CompanyName", "Purslane Tech Pte. Ltd." "\\0"',
                 f'VALUE "CompanyName", "{EMPRESA}" "\\0"', "empresa (PesqDesk.exe)")
    a.substituir(rc, 'VALUE "FileDescription", "RustDesk Remote Desktop" "\\0"',
                 f'VALUE "FileDescription", "{DESCRICAO}" "\\0"', "descrição (PesqDesk.exe)")
    a.substituir(rc, 'VALUE "InternalName", "rustdesk" "\\0"',
                 'VALUE "InternalName", "pesqdesk" "\\0"', "nome interno (PesqDesk.exe)")
    a.substituir(rc, 'VALUE "OriginalFilename", "rustdesk.exe" "\\0"',
                 f'VALUE "OriginalFilename", "{NOME_APP}.exe" "\\0"', "nome original (PesqDesk.exe)")
    a.substituir(rc, 'VALUE "ProductName", "RustDesk" "\\0"',
                 f'VALUE "ProductName", "{NOME_APP}" "\\0"', "produto (PesqDesk.exe)")
    a.substituir(rc, 'Pte. Ltd. All rights reserved." "\\0"',
                 f'Pte. Ltd. All rights reserved.{AVISO_MODIFICACAO}" "\\0"',
                 "aviso de copyright (mantido) + modificação (PesqDesk.exe)")

    for toml, alvo in (("Cargo.toml", "biblioteca"), ("libs/portable/Cargo.toml", "instalador")):
        a.substituir(toml, 'ProductName = "RustDesk"', f'ProductName = "{NOME_APP}"', f"produto ({alvo})")
        a.substituir(toml, 'FileDescription = "RustDesk Remote Desktop"',
                     f'FileDescription = "{DESCRICAO}"', f"descrição ({alvo})")
        exe = f"{NOME_APP}.exe" if alvo == "biblioteca" else NOME_INSTALADOR
        a.substituir(toml, 'OriginalFilename = "rustdesk.exe"',
                     f'OriginalFilename = "{exe}"', f"nome original ({alvo})")
        a.substituir(toml, 'Pte. Ltd. All rights reserved."',
                     f'Pte. Ltd. All rights reserved.{AVISO_MODIFICACAO}"',
                     f"aviso de copyright (mantido) + modificação ({alvo})")
    a.substituir("libs/portable/Cargo.toml",
                 'LegalCopyright = "Copyright',
                 f'CompanyName = "{EMPRESA}"\nLegalCopyright = "Copyright',
                 "empresa (instalador)")

    # 5. Ícones e logotipos
    for origem, destinos in ARQUIVOS_MARCA.items():
        for d in destinos:
            a.copiar(GERADOS / origem, d)

    return a


def main() -> int:
    for fluxo in (sys.stdout, sys.stderr):
        if hasattr(fluxo, "reconfigure"):
            fluxo.reconfigure(encoding="utf-8", errors="replace")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--verificar", action="store_true", help="apenas confere o que falta aplicar")
    args = p.parse_args()
    try:
        a = aplicar(args.verificar)
    except ErroMarca as e:
        print(f"ERRO: {e}", file=sys.stderr)
        return 1

    srv = ler_servidor()
    print(f"Servidor: {'próprio -> ' + srv['id_server'] if srv['id_server'] else 'públicos do RustDesk (servidor.ini vazio)'}")
    if args.verificar:
        if a.pendentes:
            print("Alterações PENDENTES:")
            print("\n".join(f"  - {x}" for x in a.pendentes))
            return 2
        print("Marca PesqDesk já aplicada por completo.")
        return 0
    print(f"{len(a.aplicadas)} alteração(ões) aplicada(s):" if a.aplicadas else "Nada a fazer: marca já aplicada.")
    print("\n".join(f"  - {x}" for x in a.aplicadas))
    return 0


if __name__ == "__main__":
    sys.exit(main())
