"""Unit tests for the clawcoin module."""

import pytest

from clawcoin import ClawCoinLedger, Transaction, Wallet


# ---------------------------------------------------------------------------
# Wallet tests
# ---------------------------------------------------------------------------


class TestWallet:
    def test_wallet_has_unique_address(self):
        w1 = Wallet(name="Alice")
        w2 = Wallet(name="Bob")
        assert w1.address != w2.address

    def test_wallet_default_balance_zero(self):
        wallet = Wallet(name="Alice")
        assert wallet.balance == 0.0

    def test_wallet_repr(self):
        wallet = Wallet(name="Alice")
        rep = repr(wallet)
        assert "Alice" in rep
        assert "balance" in rep


# ---------------------------------------------------------------------------
# Transaction tests
# ---------------------------------------------------------------------------


class TestTransaction:
    def test_transaction_creation(self):
        tx = Transaction(sender="aaa", recipient="bbb", amount=10.0)
        assert tx.sender == "aaa"
        assert tx.recipient == "bbb"
        assert tx.amount == 10.0

    def test_transaction_hash_is_deterministic(self):
        tx = Transaction(sender="aaa", recipient="bbb", amount=5.0, timestamp=1000.0, tx_id="xyz")
        assert tx.hash == tx.hash

    def test_transaction_hash_differs_for_different_data(self):
        tx1 = Transaction(sender="aaa", recipient="bbb", amount=5.0, timestamp=1.0, tx_id="id1")
        tx2 = Transaction(sender="aaa", recipient="bbb", amount=5.0, timestamp=1.0, tx_id="id2")
        assert tx1.hash != tx2.hash

    def test_zero_amount_raises(self):
        with pytest.raises(ValueError, match="positive"):
            Transaction(sender="aaa", recipient="bbb", amount=0.0)

    def test_negative_amount_raises(self):
        with pytest.raises(ValueError, match="positive"):
            Transaction(sender="aaa", recipient="bbb", amount=-1.0)

    def test_transaction_repr(self):
        tx = Transaction(sender="a" * 32, recipient="b" * 32, amount=7.5)
        rep = repr(tx)
        assert "7.5" in rep


# ---------------------------------------------------------------------------
# ClawCoinLedger tests
# ---------------------------------------------------------------------------


class TestClawCoinLedger:
    def setup_method(self):
        self.ledger = ClawCoinLedger()

    # Wallet management
    def test_create_wallet(self):
        wallet = self.ledger.create_wallet("Alice")
        assert wallet.name == "Alice"
        assert wallet.balance == 0.0

    def test_get_wallet(self):
        wallet = self.ledger.create_wallet("Alice")
        fetched = self.ledger.get_wallet(wallet.address)
        assert fetched is wallet

    def test_get_wallet_unknown_address_returns_none(self):
        assert self.ledger.get_wallet("nonexistent") is None

    def test_get_wallet_by_name(self):
        wallet = self.ledger.create_wallet("Alice")
        fetched = self.ledger.get_wallet_by_name("Alice")
        assert fetched is wallet

    def test_get_wallet_by_name_not_found_returns_none(self):
        assert self.ledger.get_wallet_by_name("Ghost") is None

    def test_list_wallets(self):
        self.ledger.create_wallet("Alice")
        self.ledger.create_wallet("Bob")
        wallets = self.ledger.list_wallets()
        assert len(wallets) == 2

    # Minting
    def test_mint_increases_balance(self):
        wallet = self.ledger.create_wallet("Alice")
        self.ledger.mint(wallet.address, 100.0)
        assert wallet.balance == 100.0

    def test_mint_returns_transaction(self):
        wallet = self.ledger.create_wallet("Alice")
        tx = self.ledger.mint(wallet.address, 50.0)
        assert isinstance(tx, Transaction)
        assert tx.sender == ClawCoinLedger.MINT_ADDRESS
        assert tx.recipient == wallet.address
        assert tx.amount == 50.0

    def test_mint_zero_raises(self):
        wallet = self.ledger.create_wallet("Alice")
        with pytest.raises(ValueError, match="positive"):
            self.ledger.mint(wallet.address, 0.0)

    def test_mint_negative_raises(self):
        wallet = self.ledger.create_wallet("Alice")
        with pytest.raises(ValueError, match="positive"):
            self.ledger.mint(wallet.address, -5.0)

    def test_mint_unknown_address_raises(self):
        with pytest.raises(ValueError, match="Unknown wallet"):
            self.ledger.mint("badaddress", 10.0)

    def test_multiple_mints_accumulate(self):
        wallet = self.ledger.create_wallet("Alice")
        self.ledger.mint(wallet.address, 50.0)
        self.ledger.mint(wallet.address, 25.0)
        assert wallet.balance == 75.0

    # Transfers
    def test_transfer_moves_coins(self):
        alice = self.ledger.create_wallet("Alice")
        bob = self.ledger.create_wallet("Bob")
        self.ledger.mint(alice.address, 100.0)
        self.ledger.transfer(alice.address, bob.address, 40.0)
        assert alice.balance == 60.0
        assert bob.balance == 40.0

    def test_transfer_returns_transaction(self):
        alice = self.ledger.create_wallet("Alice")
        bob = self.ledger.create_wallet("Bob")
        self.ledger.mint(alice.address, 100.0)
        tx = self.ledger.transfer(alice.address, bob.address, 10.0)
        assert isinstance(tx, Transaction)
        assert tx.sender == alice.address
        assert tx.recipient == bob.address
        assert tx.amount == 10.0

    def test_transfer_insufficient_funds_raises(self):
        alice = self.ledger.create_wallet("Alice")
        bob = self.ledger.create_wallet("Bob")
        self.ledger.mint(alice.address, 10.0)
        with pytest.raises(ValueError, match="Insufficient funds"):
            self.ledger.transfer(alice.address, bob.address, 50.0)

    def test_transfer_zero_raises(self):
        alice = self.ledger.create_wallet("Alice")
        bob = self.ledger.create_wallet("Bob")
        self.ledger.mint(alice.address, 10.0)
        with pytest.raises(ValueError, match="positive"):
            self.ledger.transfer(alice.address, bob.address, 0.0)

    def test_transfer_unknown_sender_raises(self):
        bob = self.ledger.create_wallet("Bob")
        with pytest.raises(ValueError, match="Unknown sender"):
            self.ledger.transfer("badaddress", bob.address, 10.0)

    def test_transfer_unknown_recipient_raises(self):
        alice = self.ledger.create_wallet("Alice")
        self.ledger.mint(alice.address, 10.0)
        with pytest.raises(ValueError, match="Unknown recipient"):
            self.ledger.transfer(alice.address, "badaddress", 5.0)

    def test_exact_balance_transfer(self):
        alice = self.ledger.create_wallet("Alice")
        bob = self.ledger.create_wallet("Bob")
        self.ledger.mint(alice.address, 10.0)
        self.ledger.transfer(alice.address, bob.address, 10.0)
        assert alice.balance == 0.0
        assert bob.balance == 10.0

    # Balance
    def test_balance(self):
        alice = self.ledger.create_wallet("Alice")
        self.ledger.mint(alice.address, 42.0)
        assert self.ledger.balance(alice.address) == 42.0

    def test_balance_unknown_address_raises(self):
        with pytest.raises(ValueError, match="Unknown wallet"):
            self.ledger.balance("nonexistent")

    # Transaction history
    def test_get_all_transactions(self):
        alice = self.ledger.create_wallet("Alice")
        bob = self.ledger.create_wallet("Bob")
        self.ledger.mint(alice.address, 100.0)
        self.ledger.transfer(alice.address, bob.address, 30.0)
        txs = self.ledger.get_transactions()
        assert len(txs) == 2

    def test_get_transactions_filtered_by_address(self):
        alice = self.ledger.create_wallet("Alice")
        bob = self.ledger.create_wallet("Bob")
        charlie = self.ledger.create_wallet("Charlie")
        self.ledger.mint(alice.address, 100.0)
        self.ledger.mint(bob.address, 50.0)
        self.ledger.transfer(alice.address, charlie.address, 20.0)
        alice_txs = self.ledger.get_transactions(alice.address)
        assert len(alice_txs) == 2  # mint + transfer out
        bob_txs = self.ledger.get_transactions(bob.address)
        assert len(bob_txs) == 1  # only mint

    def test_transactions_list_is_independent_copy(self):
        alice = self.ledger.create_wallet("Alice")
        self.ledger.mint(alice.address, 10.0)
        txs = self.ledger.get_transactions()
        txs.clear()
        assert len(self.ledger.get_transactions()) == 1
