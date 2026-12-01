"""The Register for the toy in try_it.py, in the shape the author writes: observe(step) and brief().

It reads only what the agent was shown: the action it sent and the text that came back.
"""


class Register:
    def __init__(self):
        self.orders = {}  # supplier -> {"sent": n, "confirmed": n, "refused": {reason: n}}

    def observe(self, step):
        action, result = step["action"], step["result"] or ""
        if not action or action.get("tool") != "send_order":
            return
        supplier = action["arguments"].get("supplier", "unknown supplier")
        rec = self.orders.setdefault(supplier, {"sent": 0, "confirmed": 0, "refused": {}})
        rec["sent"] += 1
        if "confirmed" in result:
            rec["confirmed"] += 1
        elif "refused" in result:
            reason = result.split("Missing:", 1)[1].strip(" .").lower() if "Missing:" in result else "no reason given"
            rec["refused"][reason] = rec["refused"].get(reason, 0) + 1

    def brief(self):
        lines = ["REGISTER (kept since step 1; your view holds only the last 3 steps)"]
        if not self.orders:
            lines.append("- orders: none sent yet")
        for supplier, rec in self.orders.items():
            refused = sum(rec["refused"].values())
            why = ", ".join(f"missing: {reason} x{n}" for reason, n in rec["refused"].items())
            lines.append(f"- {supplier}: orders sent {rec['sent']}, confirmed {rec['confirmed']}, refused {refused}"
                         + (f" ({why})" if why else ""))
        return "\n".join(lines)
