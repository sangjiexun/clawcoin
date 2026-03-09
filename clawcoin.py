"""
clawcoin - A simple cryptocurrency ledger implementation.

Provides Wallet, Transaction, and ClawCoinLedger classes for managing
coin balances and transfers between participants.
"""

import hashlib
import time
import uuid
from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class Wallet:
    """Represents a participant's wallet in the ClawCoin network."""

    name: str
    address: str = field(default_factory=lambda: str(uuid.uuid4()).replace("-", ""))
    balance: float = 0.0

    def __repr__(self) -> str:
        return f"Wallet(name={self.name!r}, address={self.address[:8]}..., balance={self.balance})"


@dataclass
class Transaction:
    """Represents a coin transfer between two wallets."""

    sender: str
    recipient: str
    amount: float
    timestamp: float = field(default_factory=time.time)
    tx_id: str = field(default_factory=lambda: str(uuid.uuid4()).replace("-", ""))

    def __post_init__(self) -> None:
        if self.amount <= 0:
            raise ValueError("Transaction amount must be positive")

    @property
    def hash(self) -> str:
        """Return a SHA-256 hash of the transaction data."""
        data = f"{self.sender}{self.recipient}{self.amount}{self.timestamp}{self.tx_id}"
        return hashlib.sha256(data.encode()).hexdigest()

    def __repr__(self) -> str:
        return (
            f"Transaction(from={self.sender[:8]}..., to={self.recipient[:8]}..., "
            f"amount={self.amount}, id={self.tx_id[:8]}...)"
        )


class ClawCoinLedger:
    """
    A simple ledger for the ClawCoin cryptocurrency.

    Manages wallets and records all transactions. Supports minting new
    coins (into a designated wallet) and transferring coins between wallets.
    """

    MINT_ADDRESS = "CLAWCOIN_MINT"

    def __init__(self) -> None:
        self._wallets: Dict[str, Wallet] = {}
        self._transactions: List[Transaction] = []

    # ------------------------------------------------------------------
    # Wallet management
    # ------------------------------------------------------------------

    def create_wallet(self, name: str) -> Wallet:
        """Create a new wallet with zero balance and return it."""
        wallet = Wallet(name=name)
        self._wallets[wallet.address] = wallet
        return wallet

    def get_wallet(self, address: str) -> Optional[Wallet]:
        """Return the wallet for the given address, or None if not found."""
        return self._wallets.get(address)

    def get_wallet_by_name(self, name: str) -> Optional[Wallet]:
        """Return the first wallet matching *name*, or None."""
        for wallet in self._wallets.values():
            if wallet.name == name:
                return wallet
        return None

    def list_wallets(self) -> List[Wallet]:
        """Return a list of all wallets."""
        return list(self._wallets.values())

    # ------------------------------------------------------------------
    # Coin operations
    # ------------------------------------------------------------------

    def mint(self, recipient_address: str, amount: float) -> Transaction:
        """
        Mint *amount* new ClawCoins directly into *recipient_address*.

        This is the only way to introduce new coins into the system.
        """
        if amount <= 0:
            raise ValueError("Mint amount must be positive")
        recipient = self._wallets.get(recipient_address)
        if recipient is None:
            raise ValueError(f"Unknown wallet address: {recipient_address}")
        tx = Transaction(
            sender=self.MINT_ADDRESS,
            recipient=recipient_address,
            amount=amount,
        )
        recipient.balance += amount
        self._transactions.append(tx)
        return tx

    def transfer(self, sender_address: str, recipient_address: str, amount: float) -> Transaction:
        """
        Transfer *amount* ClawCoins from *sender_address* to *recipient_address*.

        Raises ValueError if either address is unknown or if the sender has
        insufficient funds.
        """
        if amount <= 0:
            raise ValueError("Transfer amount must be positive")
        sender = self._wallets.get(sender_address)
        if sender is None:
            raise ValueError(f"Unknown sender address: {sender_address}")
        recipient = self._wallets.get(recipient_address)
        if recipient is None:
            raise ValueError(f"Unknown recipient address: {recipient_address}")
        if sender.balance < amount:
            raise ValueError(
                f"Insufficient funds: wallet {sender_address[:8]}... has {sender.balance} "
                f"but tried to send {amount}"
            )
        tx = Transaction(sender=sender_address, recipient=recipient_address, amount=amount)
        sender.balance -= amount
        recipient.balance += amount
        self._transactions.append(tx)
        return tx

    # ------------------------------------------------------------------
    # History / reporting
    # ------------------------------------------------------------------

    def get_transactions(self, address: Optional[str] = None) -> List[Transaction]:
        """
        Return all transactions, optionally filtered to those involving *address*.
        """
        if address is None:
            return list(self._transactions)
        return [
            tx for tx in self._transactions
            if tx.sender == address or tx.recipient == address
        ]

    def balance(self, address: str) -> float:
        """Return the balance of the wallet at *address*."""
        wallet = self._wallets.get(address)
        if wallet is None:
            raise ValueError(f"Unknown wallet address: {address}")
        return wallet.balance
