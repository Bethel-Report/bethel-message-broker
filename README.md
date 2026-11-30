# Bethel Message Broker

The central RabbitMQ project owns the email and report exchanges, queues, bindings, dead-letter routes, and the message contracts in `contracts/`. Backend publishes report-generation requests with the requester's email captured at request time; Worker sends the generated report as an email attachment and publishes status events. Application services must not declare production topology.

## Email route

| Kind | Name | Purpose |
|---|---|---|
| Exchange | `email.exchange` (direct, durable) | Email publications |
| Routing key | `email.send` | Routes email messages |
| Queue | `email.queue` (durable) | Worker input |
| Dead-letter exchange | `dlx.exchange` (direct, durable) | Rejected messages |
| Dead-letter queue | `email.dlq` (durable) | Messages after Worker retries are exhausted |

`definitions.template.json` is the committed source for this topology. Before RabbitMQ starts, the Compose `definitions` service renders the ignored `definitions.json` with a RabbitMQ-compatible salted SHA-256 password hash derived from `RABBITMQ_PASSWORD` in `.env`. The generated file is provisioned on broker startup. Messages must be persistent. Producers use mandatory routing and publisher confirms; Worker uses manual-effect automatic acknowledgements, bounded in-process retries, and rejects exhausted messages without requeue so RabbitMQ sends them to the DLQ. Delivery is at least once: an SMTP send followed by a process crash before acknowledgement can produce a duplicate.

## Report route

| Kind | Name | Purpose |
|---|---|---|
| Exchange | `report.exchange` (direct, durable) | Report requests and results |
| Routing keys | `report.generate`, `report.result` | Worker requests and status events |
| Queues | `report.queue`, `report.result.queue` | Worker input and Backend status input |
| Dead-letter exchange | `report.dlx.exchange` (direct, durable) | Rejected report requests |
| Dead-letter queue | `report.dlq` (durable) | Requests rejected after retries |

## Contract

The `report.generate` message includes `generationRequestId`, `bethelId`, `type`, `format`, `periodStart`, `periodEnd`, and `recipientEmail`; see `contracts/report-generation-message.schema.json`. The recipient address comes from the registered requester at generation time so later account changes do not redirect an in-flight request. Worker stores each completed report in MinIO, sends it as an email attachment, and publishes its `storageKey` in the `report.result` message. Backend persists that key and exposes it in the generation response for authenticated retrieval; see `contracts/report-result-message.schema.json`.

`contracts/email-message.schema.json` is the source of truth. The payload carries the already-rendered Keycloak message:

```json
{
  "recipientEmail": "user@example.com",
  "subject": "Verify your email",
  "textBody": "Open the verification link",
  "htmlBody": "<a href=\"https://...\">Verify email</a>"
}
```

Either body may be `null`; at least one body must contain content. Worker sends these bodies as received and never renders Keycloak templates or reconstructs action links. Treat message bodies as sensitive: do not log them, action tokens, or links.

## Start the broker

```bash
cp .env.example .env
# Set RABBITMQ_PASSWORD to a private local secret.
docker compose up -d --wait
```

This creates the shared Docker network `net1`; start this project before Backend or Worker. Configure each producer/consumer with the same username/password as `RABBITMQ_USERNAME` and `RABBITMQ_PASSWORD`. The password hash is generated automatically; do not set or commit one. Use `rabbitmq` as the hostname on `net1`, port `5672`, and virtual host `/`. The management UI is available at `http://localhost:15672`.

Backend and Worker have their own `.env` files. Set matching `RABBITMQ_USERNAME` and `RABBITMQ_PASSWORD` credentials, `RABBITMQ_VHOST=/`, `RABBITMQ_EMAIL_EXCHANGE=email.exchange`, `RABBITMQ_EMAIL_ROUTING_KEY=email.send`, and `RABBITMQ_EMAIL_QUEUE=email.queue` as applicable. Keep the broker and service credential values identical. Their Compose files set the shared-container hostname to `rabbitmq`. Keycloak reads the exchange and routing key from its service environment.

## Run the integrated local stack

After configuring Keycloak's realm email `From` address and the Worker's SMTP variables, start services in this order:

```bash
cd message-broker && docker compose up -d --wait
cd ../backend && docker compose up -d --build
cd ../worker && docker compose up -d --build
```

Creating an invitation through Backend asks Keycloak to send `VERIFY_EMAIL` and `UPDATE_PASSWORD` actions. Keycloak renders its own action email and action link, the `rabbit` provider publishes that rendered content, and Worker sends it over SMTP. For non-local deployment, set `KC_HOSTNAME` to the public Keycloak URL so generated action links point to the right host.

## CI and act

GitHub Actions and local `act` both use `.env.example` as disposable CI credentials. The workflow runs the definitions generator through Compose, checks the generated JSON, starts the complete Compose stack, and verifies that the Management API accepts those credentials. For local execution, provide Docker and `act`, then run:

```bash
act -j validate
act -j docker
```

`docker compose up -d --wait` also runs the definitions generator automatically, so no separate manual generation step is needed. The generated `definitions.json` is local runtime output and must not be committed.
