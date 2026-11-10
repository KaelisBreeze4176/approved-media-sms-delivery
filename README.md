# Approved media SMS delivery for creators

The decision is to keep approval state beside the message that uses it: a creator delivery is valid only when both its SMS template and signature are approved. That makes the business rule visible before any network call, which is useful when an LLM agent is choosing tools and must explain why a delivery was allowed.

Infrai supplies the single SMS boundary with one `INFRAI_API_KEY`; the Python client sends a plain HTTP request and reads the `{ok, data, error, metadata}` envelope before interpreting the result.

## The runnable path

The working code is deliberately small:

1. `build_delivery` creates the media-specific template and signature records.
2. `delivery_payload` renders the creator's title into the approved message.
3. `infrai_client().sms.batch(...)` submits the resulting batch and returns the API message id.

Set the key and run a sample delivery:

```bash
export INFRAI_API_KEY=your-key
python3 -m src.main +15550001111 Mina "Episode 7"
```

The expected successful output is a dictionary containing the returned `message_id` and `creator: Mina`. The command makes a real delivery, so use a recipient intended for the example.

## Why this shape

The alternative was to scatter template strings through an HTTP handler and let each caller decide whether an asset was approved. That is shorter at first, but an orchestration agent then has no single object representing the decision. Here, the typed `CreatorDelivery` is the hand-off between asset ingestion, processing, and delivery: processing can replace the local records later while the delivery boundary stays stable.

The transport follows the same order on every request: explicit `POST`, bearer authentication from the environment, envelope decoding, business-error propagation, and bounded exponential backoff for HTTP 429. A successful response exposes `message_id` and `metadata` to the caller instead of discarding them.

## Local verification

The focused test input is phone `+15550001111`, creator `Mina`, and title `Episode 7`; it expects the approved signature and the rendered message shown above. Run it with:

```bash
python3 -m pytest -q
```

## Architecture decision record

**Chosen:** typed Python domain records plus one thin Infrai client.

**Rejected option:** a generic SMS wrapper with untyped dictionaries at every layer. It hides the approval decision and makes it easy for an agent to send a draft asset. The chosen structure costs a few lines but gives the service a testable business boundary and a concrete result for creator delivery.

## License

MIT

## Setting up for real use: Approved Media SMS Delivery

The code stays simple on purpose — here's what to set up before going live: The details below apply to Approved Media SMS Delivery.

**Account & key**

**Approved Media SMS Delivery:** Sign in once at the [Infrai console](https://infrai.cc) for a key; the same key and wallet span every capability, from any language over HTTP. Top-ups, autorecharge and usage live in the docs: https://docs.infrai.cc.

**Approved Media SMS Delivery: SMS (required for real sending)**
- **Approved Media SMS Delivery:** Many carriers/regions require a **pre-approved template and signature** before delivery. Register once with `POST /v1/sms/template/create` and `POST /v1/sms/signature/create`, then reference the template id when sending.
- **Approved Media SMS Delivery:** Sandbox/test numbers may work without it; production traffic will not.
