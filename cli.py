"""
ClawCoin command-line interface.

Usage:
    python cli.py

An interactive REPL for exploring the ClawCoin ledger.
"""

import sys

from clawcoin import ClawCoinLedger


def print_help() -> None:
    print(
        "\nCommands:\n"
        "  create <name>                  Create a new wallet\n"
        "  list                           List all wallets\n"
        "  mint <name> <amount>           Mint coins into a wallet\n"
        "  send <from_name> <to_name> <amount>  Transfer coins\n"
        "  balance <name>                 Show wallet balance\n"
        "  history [name]                 Show transaction history\n"
        "  help                           Show this help message\n"
        "  quit                           Exit\n"
    )


def run(ledger: ClawCoinLedger) -> None:
    print("Welcome to ClawCoin! Type 'help' for available commands.")
    while True:
        try:
            line = input("clawcoin> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not line:
            continue

        parts = line.split()
        cmd, args = parts[0].lower(), parts[1:]

        try:
            if cmd == "create":
                if len(args) != 1:
                    print("Usage: create <name>")
                    continue
                wallet = ledger.create_wallet(args[0])
                print(f"Created wallet '{wallet.name}' with address {wallet.address}")

            elif cmd == "list":
                wallets = ledger.list_wallets()
                if not wallets:
                    print("No wallets found.")
                else:
                    for w in wallets:
                        print(f"  {w.name:20s} {w.address}  balance={w.balance}")

            elif cmd == "mint":
                if len(args) != 2:
                    print("Usage: mint <name> <amount>")
                    continue
                name, amount_str = args[0], args[1]
                amount = float(amount_str)
                wallet = ledger.get_wallet_by_name(name)
                if wallet is None:
                    print(f"Wallet '{name}' not found.")
                    continue
                tx = ledger.mint(wallet.address, amount)
                print(f"Minted {amount} CLAW into '{name}'. New balance: {wallet.balance}")

            elif cmd == "send":
                if len(args) != 3:
                    print("Usage: send <from_name> <to_name> <amount>")
                    continue
                from_name, to_name, amount_str = args[0], args[1], args[2]
                amount = float(amount_str)
                sender = ledger.get_wallet_by_name(from_name)
                recipient = ledger.get_wallet_by_name(to_name)
                if sender is None:
                    print(f"Sender wallet '{from_name}' not found.")
                    continue
                if recipient is None:
                    print(f"Recipient wallet '{to_name}' not found.")
                    continue
                ledger.transfer(sender.address, recipient.address, amount)
                print(
                    f"Sent {amount} CLAW from '{from_name}' to '{to_name}'. "
                    f"Balances: {from_name}={sender.balance}, {to_name}={recipient.balance}"
                )

            elif cmd == "balance":
                if len(args) != 1:
                    print("Usage: balance <name>")
                    continue
                wallet = ledger.get_wallet_by_name(args[0])
                if wallet is None:
                    print(f"Wallet '{args[0]}' not found.")
                    continue
                print(f"{wallet.name}: {wallet.balance} CLAW")

            elif cmd == "history":
                if args:
                    wallet = ledger.get_wallet_by_name(args[0])
                    if wallet is None:
                        print(f"Wallet '{args[0]}' not found.")
                        continue
                    txs = ledger.get_transactions(wallet.address)
                else:
                    txs = ledger.get_transactions()
                if not txs:
                    print("No transactions found.")
                else:
                    for tx in txs:
                        sender_label = (
                            "MINT"
                            if tx.sender == ClawCoinLedger.MINT_ADDRESS
                            else tx.sender[:8] + "..."
                        )
                        print(
                            f"  [{tx.tx_id[:8]}]  {sender_label} -> "
                            f"{tx.recipient[:8]}...  amount={tx.amount}"
                        )

            elif cmd in ("help", "?"):
                print_help()

            elif cmd in ("quit", "exit", "q"):
                print("Goodbye!")
                break

            else:
                print(f"Unknown command '{cmd}'. Type 'help' for available commands.")

        except ValueError as exc:
            print(f"Error: {exc}")


def main() -> None:
    ledger = ClawCoinLedger()
    run(ledger)


if __name__ == "__main__":
    main()
