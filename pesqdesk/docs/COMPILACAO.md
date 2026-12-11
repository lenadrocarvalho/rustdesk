# Como compilar o PesqDesk e gerar o `PesqDesk_Setup.exe`

O build é feito na nuvem pelo **GitHub Actions**, com o mesmo processo oficial do RustDesk.
Não é preciso instalar Rust, Flutter, LLVM, Visual Studio nem vcpkg no computador.

## Visão geral

1. O repositório do PesqDesk é um *fork* público do RustDesk, com a branch `pesqdesk` como padrão.
2. O workflow [`.github/workflows/pesqdesk-windows.yml`](../../.github/workflows/pesqdesk-windows.yml)
   faz o seguinte:
   - aplica a marca (`aplicar_marca.py`);
   - compila;
   - renomeia o executável para `PesqDesk.exe` e confere a versão e os metadados;
   - gera `PesqDesk_Setup.exe`, `PesqDesk.msi`, `PesqDesk-portatil-x64.zip` e `SHA256SUMS.txt`.
3. O primeiro build leva de 1,5 a 2,5 h, porque compila o ffmpeg e outras bibliotecas. Os
   seguintes ficam mais rápidos, graças ao cache do vcpkg.

## Gerar uma versão

**Para teste** (só artefatos):
GitHub → Actions → **PesqDesk - Windows** → *Run workflow* (branch `pesqdesk`).
Ao terminar, baixe `PesqDesk-1.5.5-windows-x64` em *Artifacts*, no rodapé da execução. Os
artefatos ficam disponíveis por 90 dias.

**Oficial** (cria uma *Release* com os binários e o código-fonte correspondente):

```powershell
git tag pesqdesk-1.5.5-1
git push origin pesqdesk-1.5.5-1
```

Use um sufixo novo (`-2`, `-3`…) a cada nova geração sobre a mesma versão do RustDesk, por exemplo
depois de preencher o servidor.

## Alterar algo e recompilar

| Quero mudar… | Onde | Depois |
|---|---|---|
| Servidor (hbbs/hbbr/chave) | `pesqdesk/config/servidor.ini` | commit + push + novo build |
| Logomarca | substituir `pesqdesk/marca/original/logo-pesqueira-original.png` e rodar `powershell -ExecutionPolicy Bypass -File pesqdesk\scripts\gerar-icones.ps1` | commit dos arquivos em `marca/gerados` + novo build |
| Nome, descrição ou empresa | constantes no topo de `pesqdesk/scripts/aplicar_marca.py` | commit + novo build |

Para conferir localmente se a marca se aplica à árvore atual (precisa de Python 3.8 ou mais novo):

```powershell
python pesqdesk/scripts/aplicar_marca.py --verificar   # não altera nada
```

Se rodar sem `--verificar` localmente, desfaça antes de commitar, porque o repositório guarda o
RustDesk original:
`git checkout -- . ; git -C libs/hbb_common checkout -- .`

## Configuração inicial do fork (feita uma única vez)

1. Crie o fork de `rustdesk/rustdesk` na conta ou organização da empresa, como repositório público
   (a AGPL exige disponibilizar o código; repositórios públicos também têm minutos de Actions
   gratuitos).
2. Envie a branch `pesqdesk` e defina-a como **branch padrão**. O botão *Run workflow* só aparece
   para workflows da branch padrão.
3. Em **Actions**, habilite os workflows do fork e **desabilite os do RustDesk** que não serão
   usados (CI, nightly, Android etc.), para não gastar minutos:
   `gh workflow list` e depois `gh workflow disable "<nome>"`.

## Assinatura digital

Os executáveis **não são assinados**: a empresa ainda não tem certificado de *code signing*.
Consequências e soluções estão em [INSTALACAO.md](INSTALACAO.md#aviso-do-windows-smartscreen).
Se um certificado for adquirido, acrescente um passo `signtool sign` no workflow, antes de
"Build PesqDesk_Setup.exe", lendo o certificado de um *secret* do GitHub. Nunca salve o
certificado no repositório.

## Compilação local (opcional, avançado)

O processo oficial está em
<https://rustdesk.com/docs/en/dev/build/windows/> e espelhado no workflow acima. Ele exige:

- Visual Studio Build Tools 2022 (C++);
- Rust 1.75;
- LLVM 15.0.6;
- Flutter 3.24.5, com o engine customizado da RustDesk;
- vcpkg no commit `9e593bb1`;
- `flutter_rust_bridge_codegen` 1.80.1.

Ao todo são cerca de 40 GB e várias horas na primeira vez.
