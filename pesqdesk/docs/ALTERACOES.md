# Registro de alterações do PesqDesk em relação ao RustDesk

Todas as alterações são aplicadas por [`scripts/aplicar_marca.py`](../scripts/aplicar_marca.py)
durante o build. Os arquivos do RustDesk no repositório **não** são editados diretamente.

## PesqDesk 1.5.5-1 (base: RustDesk 1.5.5), dezembro de 2026

### Identidade
| Arquivo do RustDesk | Alteração | Efeito |
|---|---|---|
| `libs/hbb_common/src/config.rs` | `APP_NAME`: `"RustDesk"` → `"PesqDesk"` | Nome em janelas, bandeja, serviço do Windows, pasta `C:\Program Files\PesqDesk`, configuração em `%AppData%\PesqDesk`, atalhos e "Aplicativos instalados". Também faz o app ser tratado como cliente personalizado, o que **desliga a autoatualização** que instalaria o RustDesk oficial por cima. |
| `flutter/lib/desktop/widgets/tabbar_widget.dart` | Título fixo `"RustDesk"` → `bind.mainGetAppNameSync()` | Barra de título da janela principal mostra "PesqDesk". |
| `flutter/windows/runner/Runner.rc` | CompanyName, FileDescription, InternalName, OriginalFilename, ProductName | Propriedades do `PesqDesk.exe`. O aviso de copyright da Purslane Tech foi **mantido**, com o acréscimo da nota de modificação. |
| `Cargo.toml`, `libs/portable/Cargo.toml` | Metadados `winres` | Propriedades da biblioteca e do `PesqDesk_Setup.exe`. Copyright original mantido. |

### Recursos visuais
| Destino | Origem (`marca/gerados/`) |
|---|---|
| `res/icon.ico`, `flutter/windows/runner/resources/app_icon.ico` | `icone.ico` (16 a 256 px) |
| `res/tray-icon.ico` | `icone-bandeja.ico` |
| `res/32x32.png`, `64x64.png`, `128x128.png`, `128x128@2x.png`, `icon.png` | `icone-*.png` |
| `flutter/assets/icon.png`, `icon.svg` | `icone-256.png`, `icone.svg` |
| `flutter/assets/logo.png`, `logo_light.png`, `logo_dark.png` (arquivos novos; a interface os carrega automaticamente) | `logotipo.png`, `logotipo-escuro.png` |

### Servidor (somente quando `config/servidor.ini` está preenchido)
| Arquivo | Alteração |
|---|---|
| `libs/hbb_common/src/config.rs` | `RENDEZVOUS_SERVERS` ← `id_server`; `RS_PUB_KEY` ← `chave_publica`; `DEFAULT_SETTINGS["relay-server"]` ← `relay_server` |

### Build
- Novo workflow `.github/workflows/pesqdesk-windows.yml`, derivado do job `build-for-windows-flutter`
  de `flutter-build.yml`: apenas Windows x64, sem as etapas de assinatura e publicação exclusivas
  da RustDesk. O `rustdesk.exe` gerado é renomeado para `PesqDesk.exe`.

### O que NÃO foi alterado
Protocolo, criptografia, autenticação por senha, janela de aceite de conexão, permissões,
acesso não supervisionado, transferência de arquivos, chat, serviço e drivers. Nenhum modo
oculto ou de conexão sem autorização foi adicionado.
