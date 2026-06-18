from abc import ABC, abstractmethod


class BaseAccount(ABC):
    bank_name = "Vietcombank"

    def __init__(self, account_number, owner_name, initial_balance=0):
        self.__account_number = account_number
        self.__owner_name = self._normalize_name(owner_name)
        self.__balance = initial_balance

    @property
    def balance(self):
        return self.__balance

    def _set_balance(self, new_balance):
        if isinstance(new_balance, (int, float)):
            self.__balance = new_balance

    def _normalize_name(self, name):
        return " ".join(name.strip().title().split())

    @property
    def account_number(self):
        return self.__account_number

    @property
    def owner_name(self):
        return self.__owner_name

    @abstractmethod
    def deposit(self, amount):
        pass

    @abstractmethod
    def withdraw(self, amount):
        pass

    def __add__(self, other):
        if isinstance(other, BaseAccount):
            return self.balance + other.balance
        return NotImplemented

    def __lt__(self, other):
        if isinstance(other, BaseAccount):
            return self.balance < other.balance
        return NotImplemented

    @staticmethod
    def validate_account_number(account_number):
        if not isinstance(account_number, str):
            return False
        return account_number.isdigit() and len(account_number) == 10

    @classmethod
    def update_bank_name(cls, new_name):
        cls.bank_name = new_name


class SavingsAccount(BaseAccount):
    def __init__(self, account_number, owner_name, interest_rate, initial_balance=0):
        super().__init__(account_number, owner_name, initial_balance)
        self.interest_rate = interest_rate

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("Số tiền nạp phải lớn hơn 0!")
        self._set_balance(self.balance + amount)
        return amount

    def withdraw(self, amount):
        if amount <= 0:
            raise ValueError("Số tiền rút phải lớn hơn 0!")

        penalty = amount * 0.02
        total_deduct = amount + penalty

        if self.balance < total_deduct:
            raise ValueError("Số dư không đủ để thực hiện giao dịch!")

        self._set_balance(self.balance - total_deduct)
        return amount, penalty

    def apply_interest(self):
        interest = self.balance * self.interest_rate
        self._set_balance(self.balance + interest)
        return interest

    def __str__(self):
        return (f"SavingsAccount | Chủ TK: {self.owner_name} | "
                f"Số dư: {self.balance:,.0f} VND | Lãi suất: {self.interest_rate*100:.1f}%")


class CreditAccount(BaseAccount):
    def __init__(self, account_number, owner_name, credit_limit, initial_balance=0):
        super().__init__(account_number, owner_name, initial_balance)
        self.credit_limit = credit_limit

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("Số tiền nạp phải lớn hơn 0!")
        self._set_balance(self.balance + amount)
        return amount

    def withdraw(self, amount):
        if amount <= 0:
            raise ValueError("Số tiền rút phải lớn hơn 0!")

        new_balance = self.balance - amount
        if new_balance < -self.credit_limit:
            raise ValueError("Vượt quá hạn mức thấu chi cho phép!")

        self._set_balance(new_balance)
        return amount

    def __str__(self):
        return (f"CreditAccount | Chủ TK: {self.owner_name} | "
                f"Số dư: {self.balance:,.0f} VND | Hạn mức: {self.credit_limit:,.0f} VND")


class DigitalPremiumMixin:
    def cashback_reward(self, amount):
        if amount > 5000000:
            cashback = amount * 0.01
            if hasattr(self, '_set_balance') and hasattr(self, 'balance'):
                self._set_balance(self.balance + cashback)
                return cashback
        return 0


class HybridAccount(SavingsAccount, DigitalPremiumMixin):
    def __init__(self, account_number, owner_name, interest_rate, initial_balance=0):
        super().__init__(account_number, owner_name, interest_rate, initial_balance)

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("Số tiền nạp phải lớn hơn 0!")

        super().deposit(amount)

        cashback = self.cashback_reward(amount)
        if cashback > 0:
            print(f"[Ưu đãi Premium]: Bạn được hoàn tiền 1% ({cashback:,.0f} VND) vào tài khoản!")

        return amount

    def __str__(self):
        return (f"HybridAccount | Chủ TK: {self.owner_name} | "
                f"Số dư: {self.balance:,.0f} VND | Lãi suất: {self.interest_rate*100:.1f}%")


class VNPayGateway:
    def execute_pay(self, account, amount):
        try:
            account.withdraw(amount)
            print(f"[Hệ thống VNPay]: Đang kết nối tới tài khoản {account.account_number}...")
            print(f"Xác thực thanh toán bằng Duck Typing thành công!")
            print(f"Tài khoản đã thanh toán hóa đơn giá trị: {amount:,.0f} VND.")
            print(f"Số dư mới: {account.balance:,.0f} VND.")
            return True
        except Exception as e:
            print(f"Lỗi thanh toán: {e}")
            return False


class ViettelMoneyGateway:
    def execute_pay(self, account, amount):
        try:
            account.withdraw(amount)
            print(f"[Hệ thống Viettel Money]: Đang xác thực tài khoản {account.account_number}...")
            print(f"Thanh toán qua Viettel Money thành công!")
            print(f"Tài khoản đã thanh toán hóa đơn giá trị: {amount:,.0f} VND.")
            print(f"Số dư mới: {account.balance:,.0f} VND.")
            return True
        except Exception as e:
            print(f"Lỗi thanh toán: {e}")
            return False


def process_payment(payment_gateway, account, amount):
    if not hasattr(payment_gateway, 'execute_pay'):
        print("Cổng thanh toán không hợp lệ hoặc chưa được tích hợp!")
        return False

    return payment_gateway.execute_pay(account, amount)


def display_mro_info(account):
    class_name = account.__class__.__name__
    mro_list = [cls.__name__ for cls in account.__class__.__mro__]
    print(f"\n--- MRO của lớp {class_name} ---")
    print(" -> ".join(mro_list))


def main():
    accounts = []
    current_account = None

    while True:
        print("\n===== VIETCOMBANK DIGIBANK PRO SIMULATOR =====")
        print("1. Mở tài khoản mới (Chọn loại tài khoản)")
        print("2. Xem thông tin & Kiểm tra thứ tự kế thừa (MRO)")
        print("3. Giao dịch Nạp / Rút tiền & Tính điểm thưởng (Đa hình)")
        print("4. Tích lũy / Áp dụng lãi suất định kỳ")
        print("5. Kiểm tra tính năng gộp tài khoản & So sánh (Overloading)")
        print("6. Thanh toán hóa đơn qua Cổng trung gian (Duck Typing)")
        print("7. Thoát chương trình")
        print("==============================================")

        choice = input("Chọn chức năng (1-7): ").strip()

        if choice == "1":
            print("\n--- CHỌN LOẠI TÀI KHOẢN ---")
            print("1. Savings Account (Tài khoản Tiết kiệm)")
            print("2. Credit Account (Tài khoản Tín dụng)")
            print("3. Hybrid Account (Tài khoản Đa năng)")

            acc_type = input("Chọn loại tài khoản (1-3): ").strip()

            acc_number = input("Nhập số tài khoản 10 chữ số: ").strip()
            if not BaseAccount.validate_account_number(acc_number):
                print("Số tài khoản không hợp lệ! Phải gồm đúng 10 chữ số.")
                continue

            owner_name = input("Nhập tên chủ tài khoản: ").strip()
            if not owner_name:
                print("Tên chủ tài khoản không được để trống!")
                continue

            try:
                if acc_type == "1":
                    interest_rate = float(input("Nhập lãi suất năm (ví dụ 0.05): "))
                    account = SavingsAccount(acc_number, owner_name, interest_rate)
                    print("\nMở tài khoản Tiết kiệm thành công!")

                elif acc_type == "2":
                    credit_limit = float(input("Nhập hạn mức tín dụng: "))
                    account = CreditAccount(acc_number, owner_name, credit_limit)
                    print("\nMở tài khoản Tín dụng thành công!")

                elif acc_type == "3":
                    interest_rate = float(input("Nhập lãi suất năm (ví dụ 0.05): "))
                    account = HybridAccount(acc_number, owner_name, interest_rate)
                    print("\nMở tài khoản Đa năng Hybrid thành công!")

                else:
                    print("Lựa chọn không hợp lệ!")
                    continue

                accounts.append(account)
                current_account = account
                print(f"Chủ tài khoản: {account.owner_name}")

            except ValueError as e:
                print(f"Lỗi: {e}")

        elif choice == "2":
            if current_account is None:
                print("Hệ thống chưa có thông tin tài khoản. Vui lòng mở tài khoản ở Chức năng 1 trước.")
                continue

            print(f"\n--- THÔNG TIN TÀI KHOẢN HIỆN TẠI ---")
            print(f"Loại tài khoản: {current_account.__class__.__name__}")
            print(f"Ngân hàng: {BaseAccount.bank_name}")
            print(f"Số tài khoản: {current_account.account_number}")
            print(f"Chủ tài khoản: {current_account.owner_name}")
            print(f"Số dư: {current_account.balance:,.0f} VND")

            if hasattr(current_account, 'interest_rate'):
                print(f"Lãi suất: {current_account.interest_rate*100:.1f}% / năm")

            if hasattr(current_account, 'credit_limit'):
                print(f"Hạn mức tín dụng: {current_account.credit_limit:,.0f} VND")

            display_mro_info(current_account)

        elif choice == "3":
            if current_account is None:
                print("Chưa có tài khoản! Vui lòng mở tài khoản trước.")
                continue

            print("\n--- GIAO DỊCH NẠP / RÚT TIỀN ---")
            print("1. Nạp tiền")
            print("2. Rút tiền")

            trans_type = input("Chọn giao dịch (1-2): ").strip()

            try:
                amount_input = input("Nhập số tiền: ").strip()
                amount = float(amount_input.replace(",", ""))

                if trans_type == "1":
                    result = current_account.deposit(amount)
                    print(f"\nNạp tiền thành công!")
                    print(f"Số dư mới: {current_account.balance:,.0f} VND")

                elif trans_type == "2":
                    if isinstance(current_account, SavingsAccount):
                        result, penalty = current_account.withdraw(amount)
                        print(f"\nRút tiền thành công!")
                        print(f"Số tiền rút: {amount:,.0f} VND")
                        print(f"Phí phạt rút trước hạn (2%): {penalty:,.0f} VND")
                        print(f"Số dư còn lại: {current_account.balance:,.0f} VND")
                    else:
                        result = current_account.withdraw(amount)
                        print(f"\nRút tiền thành công!")
                        if current_account.balance < 0:
                            print(f"Số tiền rút: {amount:,.0f} VND (Sử dụng hạn mức thấu chi)")
                        print(f"Số dư hiện tại: {current_account.balance:,.0f} VND")

                else:
                    print("Lựa chọn không hợp lệ!")

            except ValueError as e:
                print(f"Lỗi: {e}")

        elif choice == "4":
            if current_account is None:
                print("Chưa có tài khoản! Vui lòng mở tài khoản trước.")
                continue

            if not hasattr(current_account, 'apply_interest'):
                print("Tài khoản này không hỗ trợ tính lãi định kỳ!")
                continue

            print("\n--- TÍNH LÃI ĐỊNH KỲ ---")
            print(f"Số dư trước tính lãi: {current_account.balance:,.0f} VND")
            print(f"Lãi suất năm: {current_account.interest_rate*100:.1f}%")

            interest = current_account.apply_interest()
            print(f"Tiền lãi nhận được: +{interest:,.0f} VND")
            print(f"Số dư mới sau khi cộng lãi: {current_account.balance:,.0f} VND")

        elif choice == "5":
            if current_account is None or len(accounts) < 2:
                print("Cần ít nhất 2 tài khoản để thực hiện chức năng này!")
                continue

            print("\n--- ĐỒNG BỘ & SO SÁNH TÀI KHOẢN (OPERATOR OVERLOADING) ---")
            print(f"Tài khoản hiện tại (A): {current_account.owner_name} (Số dư: {current_account.balance:,.0f} VND)")

            print("\nDanh sách tài khoản có sẵn:")
            for i, acc in enumerate(accounts):
                print(f"{i+1}. {acc.account_number} - {acc.owner_name} (Số dư: {acc.balance:,.0f} VND)")

            try:
                choice_idx = int(input("Chọn tài khoản đối ứng (B): ")) - 1
                if choice_idx < 0 or choice_idx >= len(accounts):
                    print("Lựa chọn không hợp lệ!")
                    continue

                other_account = accounts[choice_idx]

                if other_account is current_account:
                    print("Vui lòng chọn tài khoản khác với tài khoản hiện tại!")
                    continue

                print(f"\n[Kết quả So sánh (__lt__)]: Số dư tài khoản A NHỎ HƠN "
                      f"số dư tài khoản B" if current_account < other_account else
                      f"[Kết quả So sánh (__lt__)]: Số dư tài khoản A LỚN HƠN "
                      f"số dư tài khoản B")

                total_balance = current_account + other_account
                print(f"[Kết quả Tổng hợp (__add__)]: Tổng số tiền sở hữu của cả 2 tài khoản là: "
                      f"{total_balance:,.0f} VND.")

            except (ValueError, IndexError):
                print("Lựa chọn không hợp lệ!")

        elif choice == "6":
            if current_account is None:
                print("Chưa có tài khoản! Vui lòng mở tài khoản trước.")
                continue

            print("\n--- THANH TOÁN HÓA ĐƠN QUA CỔNG TRUNG GIAN ---")
            print("1. Thanh toán qua VNPay")
            print("2. Thanh toán qua Viettel Money")

            gateway_choice = input("Chọn cổng thanh toán (1-2): ").strip()

            amount = float(input("Nhập số tiền hóa đơn: ").strip().replace(",", ""))

            if gateway_choice == "1":
                gateway = VNPayGateway()
            elif gateway_choice == "2":
                gateway = ViettelMoneyGateway()
            else:
                print("Lựa chọn không hợp lệ!")
                continue

            process_payment(gateway, current_account, amount)

        elif choice == "7":
            print("Cảm ơn đã trải nghiệm hệ thống Vietcombank Digibank Pro Simulator!")
            break

        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1-7!")


if __name__ == "__main__":
    main()