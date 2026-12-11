# Como atualizar o PesqDesk para uma nova versão do RustDesk

Como a personalização vive em `pesqdesk/` e no workflow `pesqdesk-windows.yml`, uma atualização
consiste basicamente em trazer a nova tag do RustDesk e reconstruir.

## Passo a passo

```powershell
git remote add upstream https://github.com/rustdesk/rustdesk.git   # uma única vez
git fetch upstream --tags

git checkout pesqdesk
git merge 1.5.6            # tag da nova versão do RustDesk
git submodule update --init --recursive
```

1. **Verifique se a marca ainda se aplica:**
   ```powershell
   python pesqdesk/scripts/aplicar_marca.py --verificar
   ```
   - "Alterações PENDENTES", com código de saída 2, é o esperado numa árvore limpa: está tudo certo.
   - Se aparecer `ERRO: ... esperado 1 ocorrência`, o RustDesk mudou aquele trecho. Abra o arquivo
     indicado, encontre o novo texto equivalente e atualize o trecho em `aplicar_marca.py`.
2. **Atualize o workflow:** compare `.github/workflows/pesqdesk-windows.yml` com o job
   `build-for-windows-flutter` de `.github/workflows/flutter-build.yml` da nova versão. Copie as
   mudanças em:
   - `FLUTTER_VERSION`, `SCITER_RUST_VERSION`, `LLVM_VERSION` e `VCPKG_COMMIT_ID`;
   - `VERSION`;
   - os hashes SHA-256 do engine e dos drivers;
   - passos novos ou removidos.
3. Atualize a linha "Base" em `pesqdesk/README.md` e acrescente uma entrada em `docs/ALTERACOES.md`.
4. Commit, push, rode o workflow e teste ([checklist](#checklist-de-teste)). Depois, crie a tag
   `pesqdesk-<versao>-1`.

> Não faça merge de `master` do RustDesk, que é uma versão em desenvolvimento. Use sempre tags de
> versão estável (ex.: `1.5.6`).

## Checklist de teste

- [ ] `PesqDesk_Setup.exe` abre com o ícone e o logotipo da Pesqueira.
- [ ] Propriedades → Detalhes do `.exe` mostram "PesqDesk" e "Pesqueira Contabilidade".
- [ ] Instalar cria o atalho no Menu Iniciar e o serviço "PesqDesk", e o app aparece em
      "Aplicativos instalados".
- [ ] Configurações → Rede mostra o servidor correto, e o status fica "Pronto".
- [ ] Conexão entre dois computadores: aceite, controle, transferência de arquivos e chat.
- [ ] Acesso não supervisionado com senha permanente.
- [ ] Desinstalação remove o programa, o serviço e os atalhos.
