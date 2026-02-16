class Customer:
    def __init__(self, customer_id: int, name: str, balance: float = 0.0) -> None:
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Customer name must be a non-empty string")

        if not isinstance(balance, (int, float)):
            raise ValueError("Balance must be a number")

        self.__customer_id = customer_id
        self.name = name
        self._balance = float(balance)

    @property
    def customer_id(self) -> int:
        return self.__customer_id

    @property
    def balance(self) -> float:
        return self._balance

    def increase_balance(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError("Amount must be positive")
        self._balance += amount

    def decrease_balance(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError("Amount must be positive")
        self._balance -= amount
