# PesqDesk – Acesso Remoto

Ferramenta de acesso remoto da **Pesqueira Contabilidade**, baseada no software livre
[RustDesk](https://github.com/rustdesk/rustdesk) (licença AGPL-3.0).

O PesqDesk mantém **toda** a tecnologia de conexão do RustDesk (criptografia ponta a ponta,
autorização do usuário remoto, senha, acesso não supervisionado, transferência de arquivos, chat).
As alterações se limitam à identidade visual, aos metadados e ao servidor padrão.

| Item | Valor |
|---|---|
| Base | RustDesk **1.5.5** (tag `1.5.5`, commit `c8fcee5`; `hbb_common` `4aa4ed2`) |
| Plataforma | Windows 10 e 11, x64 |
| Executável | `PesqDesk.exe` (instalado em `C:\Program Files\PesqDesk`) |
| Instalador | `PesqDesk_Setup.exe` (e `PesqDesk.msi` para implantação em massa) |
| Cores | Bordô `#701D2F` e branco `#FFFFFF` |

## Como está organizado

A personalização fica **toda nesta pasta `pesqdesk/`** e é aplicada sobre o código original do
RustDesk no momento do build. O restante do repositório continua idêntico ao RustDesk, o que torna
as atualizações futuras um simples `merge` (veja [docs/ATUALIZACAO.md](docs/ATUALIZACAO.md)).

```
pesqdesk/
├─ marca/
│  ├─ original/            logomarca oficial recebida (não editar)
│  └─ gerados/             ícones .ico/.png/.svg e logotipos gerados a partir dela
├─ config/servidor.ini     ID Server (hbbs), Relay (hbbr) e chave pública
├─ scripts/
│  ├─ gerar-icones.ps1     logomarca -> ícones e logotipos (rodar ao trocar a logo)
│  └─ aplicar_marca.py     aplica nome, metadados, ícones e servidor ao código do RustDesk
├─ servidor/               docker-compose do servidor próprio (hbbs + hbbr)
└─ docs/                   compilação, instalação, servidor, atualização, licença, alterações
.github/workflows/pesqdesk-windows.yml   build na nuvem (GitHub Actions) -> PesqDesk_Setup.exe
```

## Documentação

- [docs/COMPILACAO.md](docs/COMPILACAO.md): como gerar o `PesqDesk_Setup.exe`.
- [docs/INSTALACAO.md](docs/INSTALACAO.md): instalação, uso e desinstalação nos computadores.
- [docs/SERVIDOR.md](docs/SERVIDOR.md): como montar o servidor próprio e apontar o PesqDesk para ele.
- [docs/ATUALIZACAO.md](docs/ATUALIZACAO.md): como incorporar novas versões do RustDesk.
- [docs/LICENCA-AGPL.md](docs/LICENCA-AGPL.md): obrigações de licença e disponibilização do código.
- [docs/ALTERACOES.md](docs/ALTERACOES.md): registro de todas as modificações.
