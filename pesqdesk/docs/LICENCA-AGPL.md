# Licenciamento do PesqDesk

> Resumo prático, sem valor de parecer jurídico. Em caso de dúvida, consulte um advogado.

## O que se aplica

- O **RustDesk** é licenciado sob a **GNU AGPL-3.0** (arquivo [`LICENCE`](../../LICENCE) na raiz
  do repositório). Copyright © Purslane Tech Pte. Ltd. e colaboradores.
- O **PesqDesk** é uma *obra derivada* do RustDesk e, portanto, **também é AGPL-3.0**. A troca de
  marca **não** permite transformá-lo em software proprietário.
- As dependências (bibliotecas Rust e Dart, ffmpeg, libvpx, opus, drivers etc.) têm licenças
  próprias, todas compatíveis com a distribuição do RustDesk, e continuam valendo.

## Obrigações que decorrem da AGPL-3.0

1. **Disponibilizar o código-fonte correspondente** (seção 6) a todos que receberem o
   `PesqDesk_Setup.exe`, sejam colaboradores ou clientes. Isso inclui as modificações e os
   scripts usados para compilar (`pesqdesk/` e o workflow).
   **Como cumprimos:** o repositório do PesqDesk é um fork público no GitHub. Cada versão oficial
   é publicada como *Release* a partir de uma tag `pesqdesk-*`, e o GitHub anexa automaticamente
   o código-fonte exato daquela tag. Informe o endereço do repositório a quem receber o
   instalador, por exemplo no e-mail de envio ou na intranet.
2. **Manter os avisos de copyright e de licença.** O arquivo `LICENCE` e os avisos da Purslane
   Tech no código e nos metadados dos executáveis foram preservados. Os metadados apenas
   acrescentam a nota de modificação.
3. **Marcar as modificações** (seção 5a), com indicação de data. Isso está registrado em
   [ALTERACOES.md](ALTERACOES.md) e no histórico do git.
4. **Repassar a mesma licença**, sem restrições adicionais. Não é permitido proibir os
   destinatários de copiar, estudar ou modificar o PesqDesk.
5. **Uso pela rede** (seção 13). Se um dia o PesqDesk for oferecido como serviço acessível pela
   rede (ex.: o cliente web), os usuários desse serviço também precisam ter acesso ao código.
6. **Sem garantia**: o software é fornecido "como está" (seções 15 e 16).

## Marcas registradas

"RustDesk" e o logotipo do RustDesk são marcas da Purslane Tech. Por isso o PesqDesk usa nome,
ícones e logotipo próprios, e não se apresenta como produto oficial do RustDesk. As menções a
"RustDesk" que permanecem servem apenas para dar crédito à origem, como os avisos de copyright e
a tela "Sobre", o que é permitido e exigido.

## O servidor (rustdesk-server)

A imagem `rustdesk/rustdesk-server` também é AGPL-3.0. Usá-la sem modificações no próprio
servidor não gera obrigação adicional de publicação.
