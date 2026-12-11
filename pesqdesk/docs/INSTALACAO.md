# Instalação e uso do PesqDesk

Requisitos: Windows 10 ou Windows 11, 64 bits. A instalação exige permissão de administrador.

## Instalação padrão (um computador)

1. Execute **`PesqDesk_Setup.exe`**.
2. O PesqDesk abre já funcionando, em modo portátil. Para instalar de forma permanente, clique em
   **Instalar** na barra lateral esquerda, escolha as opções (atalhos no Menu Iniciar e na Área
   de Trabalho) e confirme o pedido de administrador do Windows.
3. Resultado da instalação:
   - Programa em `C:\Program Files\PesqDesk\PesqDesk.exe`.
   - Atalho no **Menu Iniciar** (e na Área de Trabalho, se escolhido).
   - Serviço do Windows **PesqDesk**, necessário para o acesso à tela de login, ao UAC e ao
     acesso não supervisionado.
   - Entrada em **Configurações → Aplicativos → Aplicativos instalados**, para desinstalar.

O PesqDesk usa pastas e um serviço próprios. Ele pode conviver com um RustDesk já instalado no
mesmo computador.

## Instalação silenciosa ou em massa (TI)

```powershell
# Executável (como administrador)
.\PesqDesk_Setup.exe --silent-install

# MSI (GPO, Intune, scripts)
msiexec /i PesqDesk.msi /qn
```

Comandos úteis depois de instalado (prompt de administrador):

```powershell
& "C:\Program Files\PesqDesk\PesqDesk.exe" --get-id               # mostra o ID do computador
& "C:\Program Files\PesqDesk\PesqDesk.exe" --password "SenhaForte" # define a senha permanente
```

## Aviso do Windows SmartScreen

Os executáveis ainda **não têm assinatura digital**, por isso o Windows pode exibir
"O Windows protegeu o computador". Para prosseguir, clique em **Mais informações → Executar
assim mesmo**. Antes de distribuir, confira a integridade do arquivo:

```powershell
Get-FileHash .\PesqDesk_Setup.exe -Algorithm SHA256   # compare com SHA256SUMS.txt da versão
```

A solução definitiva é assinar os executáveis com um certificado de *code signing* da empresa
(veja [COMPILACAO.md](COMPILACAO.md#assinatura-digital)). Alguns antivírus também classificam
qualquer ferramenta de acesso remoto não assinada como suspeita. Se isso acontecer, cadastre uma
exceção para `C:\Program Files\PesqDesk\`.

## Uso e segurança

- **Receber suporte:** informe ao técnico o **ID** e a **senha de uso único** exibidos na janela
  principal. A cada conexão, uma janela pede a sua **autorização**, mostra quem está conectado e
  permite encerrar o acesso a qualquer momento.
- **Acesso não supervisionado** (servidores ou estações da própria empresa): em
  Configurações → Segurança, defina uma **senha permanente** forte. Use somente com o
  consentimento do responsável pelo computador.
- **Recursos disponíveis:** tela remota, mouse e teclado, transferência de arquivos, chat,
  áudio, múltiplos monitores e impressão remota.
- **Servidor:** confira em Configurações → Rede. Os valores padrão vêm de `servidor.ini`, no
  momento do build. Veja [SERVIDOR.md](SERVIDOR.md).

## Onde ficam os dados

| O quê | Onde |
|---|---|
| Programa | `C:\Program Files\PesqDesk\` |
| Configuração do usuário | `%AppData%\PesqDesk\config\` |
| Configuração do serviço | `C:\Windows\ServiceProfiles\LocalService\AppData\Roaming\PesqDesk\config\` |
| Logs | `%AppData%\PesqDesk\log\` |

Os arquivos de configuração guardam o par de chaves de identidade do computador. Não os copie de
um computador para outro, porque isso duplicaria o ID.

## Desinstalação

Use **Configurações → Aplicativos → Aplicativos instalados → PesqDesk → Desinstalar** ou
`msiexec /x PesqDesk.msi`. Para remover também as configurações, apague depois as pastas
`PesqDesk` listadas acima.
