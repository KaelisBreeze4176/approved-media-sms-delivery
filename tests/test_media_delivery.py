from src.media_delivery import build_delivery, delivery_payload


def test_creator_delivery_uses_approved_template_and_signature():
    delivery = build_delivery("+15550001111", "Mina", "Episode 7")

    assert delivery.template.approved is True
    assert delivery.signature.approved is True
    assert delivery_payload(delivery) == {
        "messages": [{
            "to": "+15550001111",
            "body": "[Streamline Media] Hi Mina, your media release 'Episode 7' is ready to review.",
        }]
    }
