# Bethel Report Message Broker

## Sobre

Infraestrutura RabbitMQ compartilhada pelo Bethel Report. Define a topologia e os contratos das mensagens trocadas entre Backend, Keycloak e Worker.

- Roteamento de e-mails do Keycloak para o Worker.
- Distribuição de pedidos de geração de relatórios e retorno dos resultados ao Backend.
- Filas de mensagens rejeitadas para falhas após as retentativas.
- Provisionamento de usuários, permissões, exchanges, filas e bindings.
- Contratos JSON Schema para e-mails, solicitações e resultados de relatórios.

## Tecnologias

- RabbitMQ 3 com plugin de gerenciamento
- AMQP
- Python 3.12
- JSON Schema
- Docker Compose

## Pré-requisitos

- Git
- Docker com Compose v2 para execução em contêiner.
- Portas locais `5672` (AMQP) e `15672` (console de gerenciamento) disponíveis.

## Guia de instalação

1. **Clone o repositório.**

   ```bash
   git clone https://github.com/Bethel-Report/message-broker.git
   cd message-broker
   ```

2. **Crie a configuração de ambiente.**

   ```bash
   cp .env.example .env
   ```

   Defina uma senha própria em `RABBITMQ_PASSWORD`. Mantenha `RABBITMQ_USERNAME=bethel`, conforme o template, e use as mesmas credenciais no Backend e no Worker. Mantenha o `.env` e as alterações em `definitions.json` fora dos commits.

3. **Baixe as imagens, gere as definições e inicie o broker.**

   ```bash
   docker compose up -d --wait
   ```

   O Compose gera `definitions.json`, carrega a topologia na inicialização e cria a rede `net1`. Inicie o broker antes do Backend e do Worker. Na rede compartilhada, os serviços usam `rabbitmq:5672` e virtual host `/`.

Acesse o console em `http://localhost:15672` com as credenciais do `.env`.

## Testes

Com Docker e `act` instalados, rode na raiz do repositório os mesmos jobs do CI. Eles validam as definições geradas e verificam se o RabbitMQ inicia e aceita as credenciais pela API de gerenciamento.

```bash
act -j validate
act -j docker
```
