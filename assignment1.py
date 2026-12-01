import math
import re
from abc import ABC, abstractmethod
from typing import Dict, Type

class PaymentMethod(ABC):
    cred_name = ""
    cred_prompt = ""
    @abstractmethod
    def get_details(self) -> str:
        pass
    @abstractmethod
    def pay(self, amount: float) -> bool:
        pass

def _valid_amount(amount: float) -> bool:
    return isinstance(amount, (int, float)) and math.isfinite(amount) and amount > 0

class _CardPayment(PaymentMethod):
    cred_name = "card_number"
    cred_prompt = "Enter card number (12-19 digits): "
    def __init__(self, card_number: str):
        number = str(card_number).replace(" ", "").replace("-", "")
        if not number.isdigit() or not 12 <= len(number) <= 19:
            raise ValueError("Card number must contain 12 to 19 digits.")
        self._card_number = number
    def _last_four(self) -> str:
        return self._card_number[-4:]
    def pay(self, amount: float) -> bool:
        return _valid_amount(amount)

class _UPIPayment(PaymentMethod):
    cred_name = "upi_id"
    cred_prompt = "Enter UPI ID (e.g. name@bank): "
    def __init__(self, upi_id: str):
        value = str(upi_id).strip()
        if not re.fullmatch(r"[A-Za-z0-9._-]{2,}@[A-Za-z0-9.-]{2,}", value):
            raise ValueError("Enter a valid UPI ID, for example name@bank.")
        self._upi_id = value
    def pay(self, amount: float) -> bool:
        return _valid_amount(amount)

class RazorpayCardPayment(_CardPayment):
    def get_details(self) -> str:
        return f"Razorpay card ending in {self._last_four()}"

class RazorpayUPIPayment(_UPIPayment):
    def get_details(self) -> str:
        return f"Razorpay UPI ({self._upi_id})"

class StripeCardPayment(_CardPayment):
    def get_details(self) -> str:
        return f"Stripe card ending in {self._last_four()}"

class StripeUPIPayment(_UPIPayment):
    def get_details(self) -> str:
        return f"Stripe UPI ({self._upi_id})"

class FactoryPaymentMethod(ABC):
    factory: Dict[str, Type[PaymentMethod]] = {}
    @classmethod
    def get_payment_object(cls, method_type: str, **kwargs) -> PaymentMethod:
        key = str(method_type).strip().lower()
        payment_class = cls.factory.get(key)
        if payment_class is None:
            choices = ", ".join(sorted(cls.factory)) or "none"
            raise ValueError(
                f"'{method_type}' is not supported by {cls.__name__}. "
                f"Available methods: {choices}."
            )
        return payment_class(**kwargs)
    @classmethod
    @abstractmethod
    def gateway_name(cls) -> str:
        pass

class RazorpayFactory(FactoryPaymentMethod):
    factory = {"card": RazorpayCardPayment, "upi": RazorpayUPIPayment}
    @classmethod
    def gateway_name(cls) -> str:
        return "razorpay"

class StripeFactory(FactoryPaymentMethod):
    factory = {"card": StripeCardPayment, "upi": StripeUPIPayment}
    @classmethod
    def gateway_name(cls) -> str:
        return "stripe"

class Aggregator(ABC):
    name: str
    processing_fee: float
    payment_factory: Type[FactoryPaymentMethod]
    def __init__(self):
        if not hasattr(self, "payment_factory"):
            raise TypeError("An aggregator must define a payment_factory.")
    def fee_for(self, amount: float) -> float:
        self._check_amount(amount)
        return round(amount * self.processing_fee, 2)
    @staticmethod
    def _check_amount(amount: float) -> None:
        if not _valid_amount(amount):
            raise ValueError("Amount must be a number greater than zero.")
    def call_get_payment_object(self, method_type: str, amount: float, **kwargs) -> bool:
        self._check_amount(amount)
        payment = self.payment_factory.get_payment_object(method_type, **kwargs)
        return payment.pay(amount)
    @abstractmethod
    def gateway_label(self) -> str:
        pass

class RazorpayAggregator(Aggregator):
    name = "razorpay"
    processing_fee = 0.020
    payment_factory = RazorpayFactory
    def gateway_label(self) -> str:
        return "Razorpay"

class StripeAggregator(Aggregator):
    name = "stripe"
    processing_fee = 0.029
    payment_factory = StripeFactory
    def gateway_label(self) -> str:
        return "Stripe"

class AggregatorFactory:
    factory: Dict[str, Type[Aggregator]] = {
        "stripe": StripeAggregator,
        "razorpay": RazorpayAggregator,
    }
    @classmethod
    def get_aggregator_object(cls, aggregator_name: str) -> Aggregator:
        key = str(aggregator_name).strip().lower()
        aggregator_class = cls.factory.get(key)
        if aggregator_class is None:
            available = ", ".join(sorted(cls.factory))
            raise ValueError(f"Unknown gateway '{aggregator_name}'. Choose from: {available}.")
        return aggregator_class()
    @classmethod
    def register_aggregator(cls, name: str, aggregator_class: Type[Aggregator]) -> None:
        key = str(name).strip().lower()
        if not key:
            raise ValueError("Gateway name cannot be empty.")
        if not (isinstance(aggregator_class, type) and issubclass(aggregator_class, Aggregator)):
            raise TypeError("Registered class must inherit from Aggregator.")
        cls.factory[key] = aggregator_class

class PayPalCardPayment(_CardPayment):
    def get_details(self) -> str:
        return f"PayPal card ending in {self._last_four()}"

class PayPalUPIPayment(_UPIPayment):
    def get_details(self) -> str:
        return f"PayPal UPI ({self._upi_id})"

class PayPalFactory(FactoryPaymentMethod):
    factory = {"card": PayPalCardPayment, "upi": PayPalUPIPayment}
    @classmethod
    def gateway_name(cls) -> str:
        return "paypal"

class PayPalAggregator(Aggregator):
    name = "paypal"
    processing_fee = 0.025
    payment_factory = PayPalFactory
    def gateway_label(self) -> str:
        return "PayPal"

AggregatorFactory.register_aggregator("paypal", PayPalAggregator)

def _ask_choice(prompt: str, options) -> str:
    options = sorted(options)
    while True:
        answer = input(f"{prompt} ({' / '.join(options)}): ").strip().lower()
        if answer in options:
            return answer
        print(f"  Invalid choice '{answer}'. Please pick one of: {', '.join(options)}.")

def _ask_amount() -> float:
    while True:
        raw = input("Enter payment amount (INR): ").strip()
        try:
            amount = float(raw)
        except ValueError:
            print("  Amount must be a number.")
            continue
        if not _valid_amount(amount):
            print("  Amount must be greater than zero.")
            continue
        return amount

def run_payment() -> None:
    print("\n=== MULTI-GATEWAY PAYMENT ENGINE ===")
    gateway_name = _ask_choice("Select aggregator", AggregatorFactory.factory.keys())
    aggregator = AggregatorFactory.get_aggregator_object(gateway_name)
    method = _ask_choice("Select method", aggregator.payment_factory.factory.keys())
    method_class = aggregator.payment_factory.factory[method]
    while True:
        value = input(method_class.cred_prompt).strip()
        details = {method_class.cred_name: value}
        try:
            payment = aggregator.payment_factory.get_payment_object(method, **details)
            break
        except ValueError as error:
            print(f"  {error}")
    amount = _ask_amount()
    fee = aggregator.fee_for(amount)
    total = round(amount + fee, 2)
    print("\n--- Transaction summary ---")
    print(f"Gateway         : {aggregator.gateway_label()}")
    print(f"Payment details : {payment.get_details()}")
    print(f"Amount          : Rs. {amount:.2f}")
    print(f"Processing fee  : Rs. {fee:.2f} ({aggregator.processing_fee * 100:.1f}%)")
    print(f"Total charged   : Rs. {total:.2f}")
    if aggregator.call_get_payment_object(method, total, **details):
        print("\nPayment successful (simulation).")
    else:
        print("\nPayment was declined.")

def main() -> None:
    try:
        run_payment()
    except (ValueError, TypeError) as error:
        print(f"\nError: {error}")
    except (KeyboardInterrupt, EOFError):
        print("\nPayment cancelled by user.")

if __name__ == "__main__":
    main()
