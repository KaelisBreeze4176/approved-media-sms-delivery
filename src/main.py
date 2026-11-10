"""Runnable example: prepare one approved media notification and deliver it."""

from __future__ import annotations

import argparse

from .infrai_sms import infrai_client
from .media_delivery import build_delivery, delivery_payload


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("phone")
    parser.add_argument("creator_name")
    parser.add_argument("title")
    args = parser.parse_args()

    delivery = build_delivery(args.phone, args.creator_name, args.title)
    result = infrai_client().sms.batch(delivery_payload(delivery))
    print({"message_id": result.message_id, "creator": delivery.creator_name})


if __name__ == "__main__":
    main()
