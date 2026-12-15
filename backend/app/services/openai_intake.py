from __future__ import annotations

import json
from decimal import Decimal
from typing import Any, cast

import httpx

from app.ai_extraction.prompts import WORKLOAD_EXTRACTION_SYSTEM_PROMPT
from app.schemas.intake import ExtractionEnvelope
from app.schemas.models import ModelRecord, ProviderId, VerificationStatus
from app.services.model_registry import get_model_catalogue

MILLION = Decimal("1000000")
OPENAI_CHAT_COMPLETIONS_URL = "https://api.openai.com/v1/chat/completions"


class InvalidLLMResponseError(ValueError):
    """Provider output was refused, incomplete, or failed Pydantic validation."""

    def __init__(self, message: str, usage: LLMUsage | None = None) -> None:
        super().__init__(message)
        self.usage = usage


class LLMRequestError(RuntimeError):
    """Provider call failed or timed out."""


class LLMUsage:
    def __init__(self, input_tokens: int, output_tokens: int) -> None:
        self.input_tokens = input_tokens
        self.output_tokens = output_tokens


def _provider_model(model_id: str) -> ModelRecord:
    for provider in get_model_catalogue().providers:
        if provider.id == ProviderId.OPENAI:
            for model in provider.models:
                if model.id == model_id:
                    if (
                        model.availability != VerificationStatus.VERIFIED
                        or model.pricing.status != VerificationStatus.VERIFIED
                        or model.pricing.input_usd_per_million is None
                        or model.pricing.output_usd_per_million is None
                    ):
                        break
                    return model
    raise ValueError("Configured intake model is not available with verified pricing.")


def _inline_schema_refs(value: Any, definitions: dict[str, Any]) -> Any:
    if isinstance(value, list):
        return [_inline_schema_refs(item, definitions) for item in value]
    if not isinstance(value, dict):
        return value
    reference = value.get("$ref")
    if reference:
        key = reference.rsplit("/", 1)[-1]
        if key not in definitions:
            raise ValueError(f"Unsupported intake schema reference: {reference}")
        return _inline_schema_refs(definitions[key], definitions)
    return {key: _inline_schema_refs(item, definitions) for key, item in value.items()}


def extraction_json_schema() -> dict[str, Any]:
    schema = ExtractionEnvelope.model_json_schema()
    definitions = schema.pop("$defs", {})
    return cast(dict[str, Any], _inline_schema_refs(schema, definitions))


class OpenAIIntakeClient:
    def __init__(
        self,
        api_key: str,
        model_id: str,
        timeout_seconds: float = 15.0,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        self._api_key = api_key
        self._model_id = model_id
        self._model = _provider_model(model_id)
        self._timeout_seconds = timeout_seconds
        self._transport = transport

    def _payload(self, description: str, max_output_tokens: int) -> dict[str, Any]:
        return {
            "model": self._model_id,
            "messages": [
                {"role": "system", "content": WORKLOAD_EXTRACTION_SYSTEM_PROMPT},
                {"role": "user", "content": description},
            ],
            "response_format": {
                "type": "json_schema",
                "json_schema": {
                    "name": "llm_workload_extraction",
                    "strict": True,
                    "schema": extraction_json_schema(),
                },
            },
            "max_completion_tokens": max_output_tokens,
        }

    def maximum_cost_reservation(self, description: str, max_output_tokens: int) -> Decimal:
        payload_bytes = len(
            json.dumps(self._payload(description, max_output_tokens), ensure_ascii=False).encode(
                "utf-8"
            )
        )
        input_rate = Decimal(str(self._model.pricing.input_usd_per_million))
        output_rate = Decimal(str(self._model.pricing.output_usd_per_million))
        # The serialized request byte count is a conservative token upper bound.
        return (
            Decimal(payload_bytes) * input_rate + Decimal(max_output_tokens) * output_rate
        ) / MILLION

    def cost_for_usage(self, usage: LLMUsage) -> Decimal:
        input_rate = Decimal(str(self._model.pricing.input_usd_per_million))
        output_rate = Decimal(str(self._model.pricing.output_usd_per_million))
        return (
            Decimal(usage.input_tokens) * input_rate + Decimal(usage.output_tokens) * output_rate
        ) / MILLION

    async def extract(
        self, description: str, max_output_tokens: int
    ) -> tuple[ExtractionEnvelope, LLMUsage]:
        payload = self._payload(description, max_output_tokens)
        try:
            async with httpx.AsyncClient(
                timeout=self._timeout_seconds, transport=self._transport
            ) as client:
                response = await client.post(
                    OPENAI_CHAT_COMPLETIONS_URL,
                    headers={"Authorization": f"Bearer {self._api_key}"},
                    json=payload,
                )
                response.raise_for_status()
        except httpx.TimeoutException as exc:
            raise LLMRequestError("LLM request timed out.") from exc
        except httpx.HTTPError as exc:
            raise LLMRequestError("LLM provider request failed.") from exc

        try:
            body = response.json()
            choice = body["choices"][0]
            message = choice["message"]
            usage_data = body["usage"]
            usage = LLMUsage(
                input_tokens=int(usage_data["prompt_tokens"]),
                output_tokens=int(usage_data["completion_tokens"]),
            )
            if usage.input_tokens < 0 or usage.output_tokens < 0:
                raise ValueError("Negative token usage is invalid.")
            if message.get("refusal") or choice.get("finish_reason") != "stop":
                raise InvalidLLMResponseError(
                    "LLM returned a refusal or incomplete response.", usage=usage
                )
            content = message.get("content")
            if not isinstance(content, str):
                raise InvalidLLMResponseError(
                    "LLM response did not include structured JSON.", usage=usage
                )
            try:
                extracted = ExtractionEnvelope.model_validate_json(content)
            except ValueError as exc:
                raise InvalidLLMResponseError(
                    "LLM returned invalid workload data.", usage=usage
                ) from exc
            return extracted, usage
        except InvalidLLMResponseError:
            raise
        except (KeyError, IndexError, TypeError, ValueError, json.JSONDecodeError) as exc:
            raise InvalidLLMResponseError("LLM returned invalid workload data.") from exc
