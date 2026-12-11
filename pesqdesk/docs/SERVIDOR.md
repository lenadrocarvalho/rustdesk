# Servidor próprio do PesqDesk (hbbs + hbbr)

Sem servidor próprio, o PesqDesk usa os servidores públicos gratuitos do RustDesk. Funciona, mas
fica sujeito à disponibilidade e aos limites deles. Com servidor próprio, a empresa controla a
infraestrutura, e os dados de conexão não passam por terceiros.

O servidor tem dois serviços:

| Serviço | Função | Portas |
|---|---|---|
| **hbbs** (ID Server / Rendezvous) | registra os IDs e intermedeia o início das conexões | TCP 21115, 21116 · **UDP 21116** · TCP 21118 (cliente web, opcional) |
| **hbbr** (Relay) | retransmite a sessão quando não há conexão direta entre os computadores | TCP 21117 · TCP 21119 (cliente web, opcional) |

O conteúdo das sessões é criptografado de ponta a ponta. Nem o relay consegue lê-lo.

## 1. Escolher onde hospedar

- **VPS na nuvem** (recomendado): 1 vCPU, 1 GB de RAM e Linux (Ubuntu ou Debian) bastam para
  dezenas de técnicos. Precisa de IP público fixo.
- **Servidor no escritório:** precisa de IP fixo, ou de DDNS, e de redirecionamento das portas
  acima no roteador.
- Crie um nome DNS, por exemplo `acesso.<dominio-da-empresa>`, apontando para o IP do servidor.
  Com isso, uma troca futura de IP não exige recompilar o PesqDesk.

## 2. Subir o servidor (Docker)

```bash
sudo apt install -y docker.io docker-compose-plugin     # se ainda não tiver Docker
sudo mkdir -p /opt/pesqdesk-servidor && cd /opt/pesqdesk-servidor
# copie pesqdesk/servidor/docker-compose.yml para esta pasta
sudo docker compose up -d
sudo docker compose logs hbbs | head        # confira se iniciou sem erros
```

Libere no firewall do servidor e no da nuvem (ex.: com `ufw`):

```bash
sudo ufw allow 21115:21117/tcp && sudo ufw allow 21116/udp
# opcional, cliente web: sudo ufw allow 21118:21119/tcp
```

## 3. Obter a chave pública

Na primeira execução, o hbbs gera o par de chaves em `/opt/pesqdesk-servidor/data/`:

- `id_ed25519.pub`: chave **pública**. Vai para o PesqDesk.
- `id_ed25519`: chave **privada**. **Fica só no servidor.** Faça backup cifrado e nunca a coloque
  no repositório, em e-mails ou em chats.

```bash
cat /opt/pesqdesk-servidor/data/id_ed25519.pub
```

As versões atuais do servidor só aceitam clientes que tenham essa chave, o que impede o uso do
servidor por terceiros. Confira o comportamento da versão instalada na
[documentação oficial](https://rustdesk.com/docs/en/self-host/rustdesk-server-oss/).

## 4. Apontar o PesqDesk para o servidor

Preencha [`pesqdesk/config/servidor.ini`](../config/servidor.ini):

```ini
[servidor]
id_server = acesso.<dominio-da-empresa>
relay_server =                 ; vazio = mesmo host do id_server, porta 21117
chave_publica = <conteúdo de id_ed25519.pub>
```

Depois faça commit, push e gere um novo build ([COMPILACAO.md](COMPILACAO.md)). O
`aplicar_marca.py` valida os campos e recusa endereços com `http://` ou chaves malformadas.

**Computadores que já têm o PesqDesk instalado:** basta instalar o novo `PesqDesk_Setup.exe` por
cima. Outra opção, sem reinstalar, é ajustar manualmente em Configurações → Rede → Servidor de
ID/Relay, preenchendo o ID Server, o Relay e a Key.

## 5. Teste

1. Em dois computadores com o novo build, Configurações → Rede deve mostrar o servidor próprio, e
   o status na janela principal deve ficar **"Pronto"**.
2. Conecte de um ao outro pelo ID e confirme o aceite na máquina remota.
3. Para testar o relay, conecte a partir de outra rede, por exemplo o 4G do celular servindo de
   roteador.

## Manutenção

- Atualizar: `cd /opt/pesqdesk-servidor && sudo docker compose pull && sudo docker compose up -d`.
- Fazer backup periódico da pasta `data/`, que contém as chaves.
- Trocar de servidor mantendo o mesmo nome DNS e copiando a pasta `data/` dispensa novo build.
