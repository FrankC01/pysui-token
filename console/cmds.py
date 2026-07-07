#    Copyright Frank V. Castellucci
#    SPDX-License-Identifier: Apache-2.0

# -*- coding: utf-8 -*-

"""Command handlers for the pysui-token management console."""

import argparse
import sys

import pysui.sui.sui_common.sui_commands as cmd
from pysui.abstracts.async_client import AsyncClientBase
import pysui.sui.sui_grpc.suimsgs.sui.rpc.v2 as sui_prot

PACKAGE: str | None = "0xb0eaf410ca6c030f450fb0ab96e497c6007c7284f688674e78aedd1c495bd760"


UPGRADE_CAP: str | None = "0x60b999de0d5bcc6efe1f454295ea873d606098b1a4792b981f63693819b6ad3a"

TREASURY_CAP: str | None = "0x6a35fc817478d48472aae2b4535e604d180a133fab121bc38e7eef2748715b39"
DENY_CAP: str | None = "0x0c4babb3bd2f573f8af68a43e05322af1556dbfe4285999fbf62b0ad56fdd8c3"
METADATA_CAP: str | None = "0x0468096a8a21cc74936edf85ef820f17cc6865636d6b37cec6a02148fd014392"

_PACKAGE_TYPE = "package"
_UPGRADE_CAP_TYPE = "::package::UpgradeCap"
_TREASURY_CAP_FRAGMENT = "::coin::TreasuryCap<"
_DENY_CAP_FRAGMENT = "::coin::DenyCapV2<"
_METADATA_CAP_FRAGMENT = "::coin_registry::MetadataCap<"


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


def _object_id_by_exact_type(*, objects: list, object_type: str) -> str | None:
    """Find the first object id whose object_type exactly equals the given value.

    :param objects: Objects returned in a transaction execution result
    :type objects: list
    :param object_type: The exact ``object_type`` string to match (e.g. ``"package"``)
    :type object_type: str
    :return: The matching object's id, or ``None`` if not found
    :rtype: str | None
    """
    for obj in objects:
        if getattr(obj, "object_type", None) == object_type:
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

    active_address = client.config.active_address  # type: ignore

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

    tx_result: sui_prot.ExecutedTransaction = result.result_data

    if not tx_result.effects.status.success:  # type: ignore
        print("Transaction failed", file=sys.stderr)
        return

    objects = tx_result.effects.changed_objects  # type: ignore

    UPGRADE_CAP = _object_id_by_type_fragment(objects=objects, type_fragment=_UPGRADE_CAP_TYPE)
    TREASURY_CAP = _object_id_by_type_fragment(objects=objects, type_fragment=_TREASURY_CAP_FRAGMENT)
    DENY_CAP = _object_id_by_type_fragment(objects=objects, type_fragment=_DENY_CAP_FRAGMENT)
    METADATA_CAP = _object_id_by_type_fragment(objects=objects, type_fragment=_METADATA_CAP_FRAGMENT)

    PACKAGE = _object_id_by_exact_type(objects=objects, object_type=_PACKAGE_TYPE)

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


async def mint(*, client: AsyncClientBase, args: argparse.Namespace) -> None:
    """Mint pysui_token coins and transfer them to a recipient address.

    :param client: An active pysui async client
    :type client: AsyncClientBase
    :param args: Parsed arguments for the ``mint`` subcommand
    :type args: argparse.Namespace
    """
    if TREASURY_CAP is None or PACKAGE is None:
        print("TREASURY_CAP and PACKAGE must be set before minting.", file=sys.stderr)
        return

    active_address = client.config.active_address  # type: ignore

    try:
        txn = await client.transaction(initial_sender=active_address)
        await txn.move_call(
            target="0x2::coin::mint_and_transfer",
            arguments=[TREASURY_CAP, args.amount, args.recipient],
            type_arguments=[f"{PACKAGE}::pysui_token::PYSUI_TOKEN"],
        )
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

    tx_result: sui_prot.ExecutedTransaction = result.result_data

    if not tx_result.effects.status.success:  # type: ignore
        print("Transaction failed", file=sys.stderr)
        return

    print(f"Minted {args.amount} PYST to {args.recipient}")


CONSOLE_CMD_DISPATCH = {"publish": publish, "mint": mint}
