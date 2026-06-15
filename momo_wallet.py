import logging
import os
import re

# Cấu hình Logging theo định dạng yêu cầu
logging.basicConfig(
    filename="momo_transactions.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S,%f",
)
# Loại bỏ 3 chữ số cuối của microsecond để khớp chính xác format mẫu
logging.Formatter.default_msec_format = "%s,%03d"


class InvalidAmountError(Exception):
    """Ngoại lệ xảy ra khi số tiền giao dịch nhỏ hơn hoặc bằng 0."""

    pass


class InsufficientBalanceError(Exception):
    """Ngoại lệ xảy ra khi số dư ví không đủ để thực hiện chuyển tiền."""

    pass


class Wallet:
    """Lớp quản lý tài khoản ví, số dư và các nghiệp vụ tài chính."""

    def __init__(self) -> None:
        """Khởi tạo ví với số dư mặc định là 0 VNĐ."""
        self._balance: int = 0

    @property
    def balance(self) -> int:
        """Lấy số dư hiện tại của ví."""
        return self._balance

    def deposit(self, amount: int) -> None:
        """Nạp tiền vào ví.

        Args:
            amount (int): Số tiền cần nạp.

        Raises:
            InvalidAmountError: Nếu số tiền nạp <= 0.
        """
        if amount <= 0:
            logging.error(
                f"InvalidAmountError: Attempted to process {amount} VND."
            )
            raise InvalidAmountError()

        self._balance += amount
        logging.info(
            f"Deposit successful: +{amount} VND. "
            f"Current Balance: {self._balance}"
        )

    def transfer(self, phone: str, amount: int) -> None:
        """Chuyển tiền từ ví đến một số điện thoại nhận.

        Args:
            amount (int): Số tiền cần chuyển.
            phone (str): Số điện thoại người nhận.

        Raises:
            InvalidAmountError: Nếu số tiền chuyển <= 0.
            InsufficientBalanceError: Nếu số dư hiện tại không đủ.
        """
        if amount <= 0:
            logging.error(
                f"InvalidAmountError: Attempted to process {amount} VND."
            )
            raise InvalidAmountError()

        if amount > self._balance:
            logging.error(
                f"InsufficientBalanceError: Attempted to transfer "
                f"{amount} VND with balance {self._balance} VND."
            )
            raise InsufficientBalanceError()

        if amount >= 10000000:
            logging.warning(
                f"High value transaction detected: {amount} "
                f"VND to {phone}"
            )

        self._balance -= amount
        logging.info(
            f"Transfer successful: -{amount} VND to {phone}. "
            f"Current Balance: {self._balance}"
        )

    def check_balance_log(self) -> None:
        """Ghi log khi người dùng thực hiện truy vấn số dư."""
        logging.info(f"Balance checked. Current Balance: {self._balance}")


def display_menu() -> None:
    """Hiển thị Menu CLI của hệ thống Ví MoMo Giả lập."""
    print("\n========== VÍ MOMO GIẢ LẬP ==========")
    print("1. Nạp tiền vào ví")
    print("2. Chuyển tiền")
    print("3. Xem số dư hiện tại")
    print("4. Thoát chương trình")
    print("===============================================")


def validate_phone(phone: str) -> bool:
    """Kiểm tra số điện thoại người nhận có đúng định dạng 10 số hay không."""
    return bool(re.match(r"^\d{10}$", phone))


def handle_deposit(wallet: Wallet) -> None:
    """Xử lý luồng nghiệp vụ nạp tiền và bẫy lỗi dữ liệu nhập vào."""
    print("\n--- NẠP TIỀN VÀO VÍ ---")
    while True:
        try:
            amount_str = input("Nhập số tiền cần nạp: ")
            amount = int(amount_str)
            wallet.deposit(amount)
            print(f"\nNạp tiền thành công: +{amount:,} VND")
            print(f"Số dư hiện tại: {wallet.balance:,} VND")
            break
        except ValueError:
            logging.error("ValueError: Invalid numeric input for deposit.")
            print("\nLỗi: Vui lòng nhập số tiền hợp lệ.")
        except InvalidAmountError:
            print("Lỗi: Số tiền giao dịch phải lớn hơn 0.")
            break


def handle_transfer(wallet: Wallet) -> None:
    """Xử lý luồng nghiệp vụ chuyển tiền và bẫy lỗi hệ thống."""
    print("\n--- CHUYỂN TIỀN ---")
    phone = input("Nhập số điện thoại người nhận: ")
    if not validate_phone(phone):
        print("Lỗi: Số điện thoại không hợp lệ (Phải bao gồm 10 chữ số).")
        return

    try:
        amount = int(input("Nhập số tiền cần chuyển: "))
        wallet.transfer(phone, amount)
        print(f"\nChuyển tiền thành công tới số điện thoại {phone}.")
        print(f"Số tiền đã chuyển: {amount:,} VND")
        print(f"Số dư còn lại: {wallet.balance:,} VND")
    except ValueError:
        print("\nLỗi: Vui lòng nhập số tiền hợp lệ.")
    except InvalidAmountError:
        print("\nLỗi: Số tiền giao dịch phải lớn hơn 0.")
    except InsufficientBalanceError:
        print("\nGiao dịch thất bại: Số dư của bạn không đủ.")
        print(f"Số dư hiện tại: {wallet.balance:,} VND")


def handle_check_balance(wallet: Wallet) -> None:
    """Xử lý luồng nghiệp vụ hiển thị số dư hiện tại."""
    wallet.check_balance_log()
    print("\n--- SỐ DƯ VÍ MOMO ---")
    print(f"Số dư hiện tại: {wallet.balance:,} VND")


def main() -> None:
    """Hàm khởi chạy chính điều hướng toàn bộ chương trình."""
    wallet = Wallet()
    while True:
        display_menu()
        choice = input("Chọn chức năng (1-4): ")

        if choice == "1":
            handle_deposit(wallet)
        elif choice == "2":
            handle_transfer(wallet)
        elif choice == "3":
            handle_check_balance(wallet)
        elif choice == "4":
            print("\nCảm ơn bạn đã sử dụng dịch vụ")
            logging.info("System shutdown")
            break
        else:
            print("Chức năng không hợp lệ. Vui lòng chọn từ 1 đến 4.")


if __name__ == "__main__":
    main()