"""Part Three: Timi's tools. Each is a normal function with @tool on top.
The docstring is the advert the model reads to decide when to use it."""
import csv
import os
import re
from datetime import datetime
from pathlib import Path

from langchain.tools import tool

LEADS_FILE = Path(__file__).parent / "leads.csv"


@tool
def get_time() -> str:
    """Get today's date and the current time on this computer."""
    return datetime.now().strftime("%A %d %B %Y, %H:%M")


@tool
def calculate(expression: str) -> str:
    """Work out a sum, like 800000 * 0.1 + 25000. Only numbers and + - * / ( ) are allowed."""
    if not re.fullmatch(r"[0-9+\-*/(). ]+", expression):
        return "Only numbers and + - * / ( ) are allowed."
    try:
        return str(eval(expression))  # safe: the pattern above allows only arithmetic
    except Exception as error:
        return f"That sum did not work: {error}"


@tool
def convert_currency(amount: float, from_currency: str) -> str:
    """Convert an amount between Nigerian naira (NGN) and US dollars (USD).

    Use it whenever a client gives an amount in one currency and wants the other.
    from_currency must be NGN or USD.
    """
    rate = os.getenv("NAIRA_PER_DOLLAR")
    if not rate:
        return "The exchange rate is not set, so I cannot convert. Tito M can confirm it."
    rate = float(rate)
    code = from_currency.strip().upper()
    if code == "NGN":
        return f"{amount:,.0f} naira is about {amount / rate:,.2f} US dollars (at {rate:,.0f} naira per dollar)."
    if code == "USD":
        return f"{amount:,.2f} US dollars is about {amount * rate:,.0f} naira (at {rate:,.0f} naira per dollar)."
    return "I can only convert between NGN and USD."


@tool
def request_consultation(name: str, contact: str, need: str) -> str:
    """Pass a client's request to Tito M so he can follow up with them.

    Use it only after the client has given their name, a phone number or email,
    and a short description of what they need, and has agreed to be contacted.
    """
    is_new = not LEADS_FILE.exists()
    with LEADS_FILE.open("a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if is_new:
            writer.writerow(["time", "name", "contact", "need"])
        writer.writerow([datetime.now().isoformat(timespec="seconds"), name, contact, need])
    return f"Saved. Tito M will contact {name} at {contact}."
