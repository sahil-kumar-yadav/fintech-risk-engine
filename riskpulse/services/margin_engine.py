from typing import Dict, Any
import math

# Simple, pluggable margin models for RiskPulse


class MarginModel:
    def __init__(self, initial_rate: float = 0.05, var_rate: float = 0.02, multiplier: float = 1.0):
        self.initial_rate = initial_rate
        self.var_rate = var_rate
        self.multiplier = multiplier

    def required_margin(self, price: float, qty: float) -> float:
        """Compute a required margin given price and position quantity.

        - Initial margin = initial_rate * notional
        - VaR margin (simple) = var_rate * notional
        - Required = multiplier * max(initial, var)
        """
        notional = abs(price * qty)
        im = self.initial_rate * notional
        var = self.var_rate * notional
        required = self.multiplier * max(im, var)
        return required


DEFAULT_MODEL = MarginModel()


def snapshot_for_position(model: MarginModel, price: float, position: Dict[str, Any]) -> Dict[str, Any]:
    qty = float(position.get("qty", 0.0))
    client_id = position.get("client_id")
    mtm = price * qty
    req = model.required_margin(price, qty)
    return {
        "client_id": client_id,
        "symbol": position.get("symbol"),
        "qty": qty,
        "price": price,
        "mtm": mtm,
        "required_margin": req,
    }
