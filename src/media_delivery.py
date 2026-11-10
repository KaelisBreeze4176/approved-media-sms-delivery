"""Approved SMS assets and the creator-delivery decision."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class SmsTemplate:
    name: str
    body: str
    approved: bool = True


@dataclass(frozen=True)
class SmsSignature:
    label: str
    approved: bool = True


@dataclass(frozen=True)
class CreatorDelivery:
    phone: str
    creator_name: str
    title: str
    template: SmsTemplate
    signature: SmsSignature


def build_delivery(phone: str, creator_name: str, title: str) -> CreatorDelivery:
    template = SmsTemplate(
        name="media-release-ready",
        body="Hi {creator_name}, your media release '{title}' is ready to review.",
    )
    signature = SmsSignature(label="Streamline Media")
    if not template.approved or not signature.approved:
        raise ValueError("delivery assets must be approved")
    return CreatorDelivery(phone, creator_name, title, template, signature)


def delivery_payload(delivery: CreatorDelivery) -> dict[str, object]:
    message = delivery.template.body.format(
        creator_name=delivery.creator_name, title=delivery.title
    )
    return {
        "messages": [
            {"to": delivery.phone, "body": f"[{delivery.signature.label}] {message}"}
        ],
    }
