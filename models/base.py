"""Abstract base classes for Intorsing System."""

from abc import ABC, abstractmethod


class PaymentGateway(ABC):
    """Abstract base class for all payment methods."""

    def __init__(self, gateway_name: str) -> None:
        if not gateway_name or not gateway_name.strip():
            raise ValueError("Gateway name cannot be empty.")
        self.gateway_name = gateway_name.strip()

    @abstractmethod
    def process_payment(self, amount: float) -> bool:
        """Process a payment of given amount."""
        raise NotImplementedError
