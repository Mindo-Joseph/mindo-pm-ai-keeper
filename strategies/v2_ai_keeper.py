from nautilus_trader.model import Order
class MyV2KeeperStrategy(...):  # inherit from your repo's base
    def on_signal(self, signal):
        order = Order(
            instrument=self.instrument,
            side=signal["side"],
            price=signal["price"],
            size=signal.get("risk_adjusted_size", 0.5),  # tiny for $200 start
            builder=self.builder_code
        )
        self.submit_order(order)