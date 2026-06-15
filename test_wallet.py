import os
import unittest
from momo_wallet import (
    Wallet,
    InvalidAmountError,
    InsufficientBalanceError,
)


class TestWallet(unittest.TestCase):
    """Bộ kiểm thử đơn vị cho lớp xử lý nghiệp vụ Wallet."""

    def setUp(self) -> None:
        """Khởi tạo một thực thể Wallet mới trước mỗi ca kiểm thử."""
        self.wallet = Wallet()

    def test_deposit_success(self) -> None:
        """Kiểm tra nạp tiền đúng quy định có tăng số dư chính xác không."""
        self.wallet.deposit(500000)
        self.assertEqual(self.wallet.balance, 500000)

        self.wallet.deposit(10000)
        self.assertEqual(self.wallet.balance, 510000)

    def test_transfer_insufficient_balance(self) -> None:
        """Kiểm tra hàm chuyển tiền có kích hoạt lỗi khi vượt số dư."""
        self.wallet.deposit(300000)
        with self.assertRaises(InsufficientBalanceError):
            self.wallet.transfer("0987654321", 500000)

    def test_invalid_amount(self) -> None:
        """Kiểm tra kích hoạt InvalidAmountError khi nạp/chuyển số tiền âm."""
        # Kiểm tra nạp tiền âm
        with self.assertRaises(InvalidAmountError):
            self.wallet.deposit(-100000)

        # Kiểm tra chuyển tiền âm
        self.wallet.deposit(200000)
        with self.assertRaises(InvalidAmountError):
            self.wallet.transfer("0987654321", -50000)


if __name__ == "__main__":
    unittest.main()