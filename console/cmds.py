#    Copyright Frank V. Castellucci
#    SPDX-License-Identifier: Apache-2.0

# -*- coding: utf-8 -*-

"""Command handlers for the pysui-token management console."""

import argparse
import sys

import pysui.sui.sui_common.sui_commands as cmd
from pysui.abstracts.async_client import AsyncClientBase

PACKAGE: str | None = None
UPGRADE_CAP: str | None = None
TREASURY_CAP: str | None = None
DENY_CAP: str | None = None
METADATA_CAP: str | None = None

_UPGRADE_CAP_TYPE = "0x2::package::UpgradeCap"
_TREASURY_CAP_FRAGMENT = "::coin::TreasuryCap<"
_DENY_CAP_FRAGMENT = "::coin::DenyCapV2<"
_METADATA_CAP_FRAGMENT = "::coin::MetadataCap<"


def _object_id_by_type_fragment(*, objects: list, type_fragment: str) -> str | None:
    """Find the first object id whose object_type contains the given fragment.

    :param objects: Objects returned in a transaction execution result
    :type objects: list
    :param type_fragment: A substring to match against each object's ``object_type``
    :type type_fragment: str
    :return: The matching object's id, or ``None`` if not found
    :rtype: str | None
    """
    for obj in objects:
        object_type = getattr(obj, "object_type", None) or ""
        if type_fragment in object_type:
            return getattr(obj, "object_id", None)
    return None


async def publish(*, client: AsyncClientBase, args: argparse.Namespace) -> None:
    """Publish the pysui_token Move package to devnet and record created object ids.

    :param client: An active pysui async client
    :type client: AsyncClientBase
    :param args: Parsed arguments for the ``publish`` subcommand
    :type args: argparse.Namespace
    """
    global PACKAGE, UPGRADE_CAP, TREASURY_CAP, DENY_CAP, METADATA_CAP  # pylint: disable=global-statement

    active_address = client.config.active_address # type: ignore

    try:
        txn = await client.transaction(initial_sender=active_address)
        upc = await txn.publish(project_path=args.package)
        await txn.transfer_objects(transfers=[upc], recipient=active_address)
        txdict = await txn.build_and_sign(
            gas_budget=args.budget,
            use_gas_objects=[args.gas] if args.gas else None,
        )
        result = await client.execute(command=cmd.ExecuteTransaction(**txdict))
    except RuntimeError as exc:
        print(exc.args, file=sys.stderr)
        return

    if not result.is_ok():
        print(result.result_string, file=sys.stderr)
        return

    objects = result.result_data.objects.objects

    UPGRADE_CAP = _object_id_by_type_fragment(
        objects=objects, type_fragment=_UPGRADE_CAP_TYPE
    )
    TREASURY_CAP = _object_id_by_type_fragment(
        objects=objects, type_fragment=_TREASURY_CAP_FRAGMENT
    )
    DENY_CAP = _object_id_by_type_fragment(
        objects=objects, type_fragment=_DENY_CAP_FRAGMENT
    )
    METADATA_CAP = _object_id_by_type_fragment(
        objects=objects, type_fragment=_METADATA_CAP_FRAGMENT
    )

    upgrade_cap_object = next(
        (obj for obj in objects if getattr(obj, "object_id", None) == UPGRADE_CAP),
        None,
    )
    if upgrade_cap_object is not None:
        PACKAGE = getattr(upgrade_cap_object, "json", {}).get("package")

    found = {
        "package": PACKAGE,
        "upgrade_cap": UPGRADE_CAP,
        "treasury_cap": TREASURY_CAP,
        "deny_cap": DENY_CAP,
        "metadata_cap": METADATA_CAP,
    }
    for name, value in found.items():
        status = value if value else "NOT FOUND"
        print(f"{name}: {status}")


CONSOLE_CMD_DISPATCH = {"publish": publish}
