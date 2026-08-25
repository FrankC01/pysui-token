#    Copyright Frank V. Castellucci
#    SPDX-License-Identifier: Apache-2.0

# -*- coding: utf-8 -*-

"""Command handlers for the pysui-token management console."""

import argparse
import datetime
import json
import pathlib
import re
import sys

import pysui.sui.sui_common.sui_commands as cmd
from pysui.abstracts.async_client import AsyncClientBase
import pysui.sui.sui_grpc.suimsgs.sui.rpc.v2 as sui_prot

_CONSOLE_MODULE_PATH = pathlib.Path(__file__)

PACKAGE: str | None = "0x555a30e26e446cab362e213a87ccf2c0e311e945fdaeb239e7fa3b2dc52d9a30"


UPGRADE_CAP: str | None = "0xddd1e8f58f125b4eceef54d1ade95ead7985e5da63360cb4d7db0be38c9d0031"

TREASURY_CAP: str | None = "0xe2bf1270c734f285480224f0389eebcb368895e37baddb5278b0c2e05ad49362"
DENY_CAP: str | None = "0xc7a65f0939b01d8450bd4d99a40ef25082dc071d998eaa26c96b894f10bdf1db"
METADATA_CAP: str | None = "0x4634f23f51714a6751edaf8c49affa62608739664f47e0f8bf56a1b1adf7d225"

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


def _persist_defaults(*, values: dict[str, str | None]) -> None:
    """Rewrite this module's own source file, updating module-level default literals.

    Keeps ``console/cmds.py``'s hardcoded defaults in sync with the last successful
    devnet transaction, so the next console invocation starts from current ids
    instead of stale ones.

    :param values: Mapping of module-level constant name to its new value
    :type values: dict[str, str | None]
    """
    source = _CONSOLE_MODULE_PATH.read_text(encoding="utf-8")
    for name, value in values.items():
        literal = "None" if value is None else f'"{value}"'
        source = re.sub(
            rf"^{name}: str \| None = .*$",
            f"{name}: str | None = {literal}",
            source,
            count=1,
            flags=re.MULTILINE,
        )
    _CONSOLE_MODULE_PATH.write_text(source, encoding="utf-8")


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
        "PACKAGE": PACKAGE,
        "UPGRADE_CAP": UPGRADE_CAP,
        "TREASURY_CAP": TREASURY_CAP,
        "DENY_CAP": DENY_CAP,
        "METADATA_CAP": METADATA_CAP,
    }
    _persist_defaults(values=found)
    for name, value in found.items():
        status = value if value else "NOT FOUND"
        print(f"{name.lower()}: {status}")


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


async def export_ids(*, client: AsyncClientBase, args: argparse.Namespace) -> None:
    """Export the currently captured object ids to a JSON file under ``~/.pysui``.

    Writes ``package_id``, ``upgrade_cap``, ``treasury_cap``, ``deny_cap``, and
    ``metadata_cap`` from this module's current state to
    ``~/.pysui/pysui_token_<YYYY-MM-DD>.json``.

    :param client: An active pysui async client (unused, kept for dispatch signature parity)
    :type client: AsyncClientBase
    :param args: Parsed arguments for the ``export-ids`` subcommand (unused, kept for
        dispatch signature parity)
    :type args: argparse.Namespace
    """
    ids = {
        "package_id": PACKAGE,
        "upgrade_cap": UPGRADE_CAP,
        "treasury_cap": TREASURY_CAP,
        "deny_cap": DENY_CAP,
        "metadata_cap": METADATA_CAP,
    }

    output_dir = pathlib.Path.home() / ".pysui"
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / f"pysui_token_{datetime.date.today().isoformat()}.json"
    output_path.write_text(json.dumps(ids, indent=2) + "\n", encoding="utf-8")

    print(f"Wrote {output_path}")


CONSOLE_CMD_DISPATCH = {"publish": publish, "mint": mint, "export-ids": export_ids}
