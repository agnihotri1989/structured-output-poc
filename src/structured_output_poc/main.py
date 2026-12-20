
import json
from typing import Literal
from pydantic import BaseModel, Field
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




if __name__ == "__main__":
    run_poc()
