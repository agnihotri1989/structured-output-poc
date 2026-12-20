
import json
from typing import Literal
from pydantic import BaseModel, Field, ValidationError
from rich.console import Console
from rich.panel import Panel

# create an obejct of console
console = Console()


class ExpenseItem(BaseModel):
    name: str = Field(description="Item name like 'plain Rice'")
    quantity: int = Field(ge=1, description="atleast 1 quantity")


class ExpenseRecord(BaseModel):
    merchant: str = Field(description="name of shop or an app like 'Swiggy'")
    category: Literal["food", "travel", "shopping", "bills"]
    total_amount_inr: float = Field(gt=0, description="Amount 0 se zyada hona chahiye")
    payment_mode: Literal["upi", "card", "cash"]
    items: list[ExpenseItem]


def fake_llm_call(user_text: str, mode: Literal["normal", "basic_json", "strict_json"]) -> str:
    """Asli LLM API ke 3 alag-alag behaviors simulate kar raha hai."""

    if mode == "normal":
        # Mode 1: Sirf prompt mein bola "JSON dena" -> LLM chatty text aur markdown jod deta hai
        return (
            'Zaroor! Ye raha aapka expense JSON:\n'
            '```json\n'
            '{"merchant": "Swiggy", "total_amount_inr": 645}\n'
            '```'
        )

    if mode == "basic_json":

        # here converting the python dict to json string using json.dumps() to ensure valid JSON output
        return json.dumps({
            "merchant": "Swiggy",
            "category": "khana",
            "total_amount_inr": "645 rupees",
            "payment_mode": "upi",
            "items": [],
        })

  
    return json.dumps({
        "merchant": "Swiggy",
        "category": "food",
        "total_amount_inr": 645.0,
        "payment_mode": "upi",
        "items": [
            {"name": "Biryani", "quantity": 2},
            {"name": "Coke", "quantity": 1},
        ],
    })


def run_poc() -> None:
    user_input = "Today, I ordered 2 biryanis and 1 Coke from Swiggy; the total came to 645 rupees, which I paid via UPI."
    console.print(f"\n[bold cyan]User Input:[/bold cyan] {user_input}\n")

    schema_blueprint = ExpenseRecord.model_json_schema()
    console.print(
        Panel(
            json.dumps(schema_blueprint, indent=2) ,
            title="The blueprint that is sent to Lalam’s ‘Strict Jason’ mode.",
            border_style="blue",
        )
    )

    for mode in ("normal", "basic_json", "strict_json"):
        raw_output = fake_llm_call(user_input, mode)
        console.print(f"\n[bold yellow]--- Testing Mode: {mode.upper()} ---[/bold yellow]")

        try:
            # Pydantic v2 ka modern & superfast Rust-powered JSON parser
            # here raw_output is a string, so we use model_validate_json to validate and parse it into a Python object and it is validated against the ExpenseRecord model for type as well
            # like herr category is a string but in the raw_output it is "khana" which is not in the allowed values of category, so it will raise a ValidationError
            record = ExpenseRecord.model_validate_json(raw_output)

            # Ab `record` ek 100% safe Python object hai — direct dot (.) notation use karein!
            console.print(
                Panel.fit(
                    f"[bold green]✔ 100% Valid Structured Output![/bold green]\n"
                    f"Merchant: {record.merchant}\n"
                    f"Category: {record.category}\n"
                    f"Amount:   ₹{record.total_amount_inr:.2f} ({record.payment_mode.upper()})\n"
                    f"Items:    {', '.join(f'{i.quantity}x {i.name}' for i in record.items)}",
                    border_style="green",
                )
            )
        except ValidationError as err:
            # Pydantic exact batata hai ki kahan aur kyun fail hua
            first_error = err.errors()[0]
            console.print(
                f"[bold red]✖ Validation Failed![/bold red] "
                f"Field: [white]{first_error['loc']}[/white] -> {first_error['msg']}"
            )




if __name__ == "__main__":
    run_poc()
