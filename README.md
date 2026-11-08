# Bethel Message Broker

Serviço de mensageria baseado em RabbitMQ para o ecossistema Bethel.

## Requisitos

- Docker
- Docker Compose

## Configuração

Copie o arquivo de variáveis de ambiente e ajuste conforme necessário:

```bash
cp .env.example .env
```

## Execução

```bash
docker compose up -d
```

O painel de gerenciamento estará disponível em `http://localhost:15672`.

## Portas

| Serviço             | Porta |
|---------------------|-------|
| AMQP                | 5672  |
| Management (HTTP)   | 15672 |
