/// Module: pysui_token
///
/// Defines the `PYSUI_TOKEN` regulated coin: a self-provisioned devnet coin
/// used to unblock pysui Confidential Transfer client work (pysui #79) ahead
/// of Mysten's public CT deployment. Regulated (not plain) so that specific
/// addresses can be frozen via `DenyCapV2` if needed during CT testing.
module pysui_token::pysui_token;

use sui::coin_registry;

/// One-time witness for the `PYSUI_TOKEN` coin.
public struct PYSUI_TOKEN has drop {}

/// Module initializer, called once on publish. Creates the currency as
/// regulated and sends `TreasuryCap`, `DenyCapV2`, and `MetadataCap` to the
/// publisher, who retains sole control of minting, burning, and deny-listing.
fun init(otw: PYSUI_TOKEN, ctx: &mut TxContext) {
    let (mut currency, treasury_cap) = coin_registry::new_currency_with_otw(
        otw,
        9, // Decimals — matches SUI's native decimals
        b"PYT".to_string(), // Symbol
        b"Pysui Token".to_string(), // Name
        b"Self-provisioned devnet coin unblocking pysui Confidential Transfer testing".to_string(), // Description
        b"".to_string(), // Icon URL
        ctx,
    );

    let deny_cap = currency.make_regulated(true, ctx);
    let metadata_cap = currency.finalize(ctx);
    let sender = ctx.sender();

    transfer::public_transfer(treasury_cap, sender);
    transfer::public_transfer(deny_cap, sender);
    transfer::public_transfer(metadata_cap, sender);
}
