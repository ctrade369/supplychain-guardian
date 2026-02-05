from datetime import datetime

# ---- In-memory event bus ----
class EventBus:
    def __init__(self):
        self.handlers = {}

    def subscribe(self, event_type, handler):
        self.handlers.setdefault(event_type, []).append(handler)

    def publish(self, event):
        print(f"\n[EVENT] {event['type']}")
        for handler in self.handlers.get(event["type"], []):
            handler(event)


bus = EventBus()

# ---- State ----
STATE = {
    "inventory": {
        "SKU_ABC123": {
            "warehouse": "DELHI_WH",
            "on_hand": 120,
            "daily_demand": 50
        }
    }
}

# ---- Agents ----

def delay_detection_agent(event):
    if event["eta_delay_days"] >= 2:
        bus.publish({
            "type": "ShipmentDelayDetected",
            "sku": event["sku"],
            "delay_days": event["eta_delay_days"]
        })


def impact_analysis_agent(event):
    inv = STATE["inventory"][event["sku"]]
    days_left = inv["on_hand"] // inv["daily_demand"]

    if days_left <= event["delay_days"]:
        bus.publish({
            "type": "StockoutRiskDetected",
            "sku": event["sku"],
            "risk": "HIGH",
            "days_left": days_left
        })


def mitigation_planner_agent(event):
    bus.publish({
        "type": "MitigationProposed",
        "sku": event["sku"],
        "action": "EMERGENCY_REORDER",
        "supplier": "BackupSupplier_B"
    })


def action_agent(event):
    print(
        f"\n🚨 ACTION EXECUTED\n"
        f"SKU: {event['sku']}\n"
        f"Action: {event['action']}\n"
        f"Supplier: {event['supplier']}\n"
    )


# ---- Wire agents ----
bus.subscribe("ShipmentStatusUpdated", delay_detection_agent)
bus.subscribe("ShipmentDelayDetected", impact_analysis_agent)
bus.subscribe("StockoutRiskDetected", mitigation_planner_agent)
bus.subscribe("MitigationProposed", action_agent)


# ---- Seed event ----
if __name__ == "__main__":
    bus.publish({
        "type": "ShipmentStatusUpdated",
        "sku": "SKU_ABC123",
        "eta_delay_days": 3
    })

