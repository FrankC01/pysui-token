#    Copyright Frank V. Castellucci
#    SPDX-License-Identifier: Apache-2.0

# -*- coding: utf-8 -*-

"""Argument parser construction for the pysui-token management console."""

import argparse
from decimal import Decimal

_PYST_PER_PYT = Decimal(10) ** 9


def _parse_amount(value: str) -> int:
    """Parse a mint amount, accepting raw PYST or a PYT-suffixed shorthand.

    :param value: Amount as a plain integer string of PYST (e.g. ``"1000000"``),
        or a PYT-suffixed shorthand (e.g. ``"1P"`` for 1 PYT, ``"1.5P"`` for 1.5 PYT)
    :type value: str
    :return: The amount expressed in PYST (the smallest unit)
    :rtype: int
    """
    value = value.strip()
    if value.upper().endswith("P"):
        return int(Decimal(value[:-1]) * _PYST_PER_PYT)
    return int(value)


def build_parser(*, argv: list[str]) -> argparse.Namespace:
    """Build and parse command line arguments for the console.

    :param argv: Command line argument list (excluding program name)
    :type argv: list[str]
    :return: Parsed arguments, including the resolved ``subcommand`` attribute
    :rtype: argparse.Namespace
    """
    parser = argparse.ArgumentParser(
        prog="console", description="pysui-token management console"
    )
    subparser = parser.add_subparsers(title="commands", dest="subcommand")

    publish_parser = subparser.add_parser(
        "publish", help="Publish the pysui_token Move package to devnet."
    )
    publish_parser.add_argument(
        "-p",
        "--package",
        required=True,
        help="Path to the Move package folder to publish.",
    )
    publish_parser.add_argument(
        "-g",
        "--gas",
        required=False,
        default=None,
        help="Gas object ID to pay the transaction from. Optional.",
    )
    publish_parser.add_argument(
        "-b",
        "--budget",
        required=False,
        default=None,
        type=str,
        help="Transaction gas budget. Optional.",
    )
    publish_parser.set_defaults(subcommand="publish")

    mint_parser = subparser.add_parser(
        "mint", help="Mint pysui_token coins and transfer them to a recipient address."
    )
    mint_parser.add_argument(
        "-a",
        "--amount",
        required=True,
        type=_parse_amount,
        help="Amount to mint: raw PYST (e.g. 1000000) or PYT shorthand (e.g. 1P for 1 PYT).",
    )
    mint_parser.add_argument(
        "-r",
        "--recipient",
        required=True,
        type=str,
        help="Recipient address to receive the minted coin.",
    )
    mint_parser.add_argument(
        "-g",
        "--gas",
        required=False,
        default=None,
        help="Gas object ID to pay the transaction from. Optional.",
    )
    mint_parser.add_argument(
        "-b",
        "--budget",
        required=False,
        default=None,
        type=str,
        help="Transaction gas budget. Optional.",
    )
    mint_parser.set_defaults(subcommand="mint")

    export_ids_parser = subparser.add_parser(
        "export-ids",
        help="Export captured object ids to ~/.pysui/pysui_token_<date>.json.",
    )
    export_ids_parser.set_defaults(subcommand="export-ids")

    return parser.parse_args(argv)
