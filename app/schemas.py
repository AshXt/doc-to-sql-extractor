from pydantic import BaseModel, Field
from typing import List


class LineItem(BaseModel):
    description: str = Field(..., description="Name or description of the product or service")
    quantity: float = Field(..., description="Number of units billed")
    unit_price: float = Field(..., description="Price per single unit")
    line_total: float = Field(..., description="Total cost for this line item (quantity * unit_price)")


class Invoice(BaseModel):
    vendor_name: str = Field(..., description="Company or supplier issuing the invoice")
    invoice_number: str = Field(..., description="Unique invoice ID or reference number")
    invoice_date: str = Field(..., description="Date the invoice was issued (YYYY-MM-DD if available)")
    currency: str = Field(default="USD", description="3-letter currency code such as USD, PKR, GBP, or EUR")
    subtotal: float = Field(..., description="Total amount before tax")
    tax_amount: float = Field(default=0.0, description="Total tax applied; 0.0 if no tax is listed")
    total_amount: float = Field(..., description="Final amount payable (subtotal + tax_amount)")
    line_items: List[LineItem] = Field(..., description="All individual billed items on the invoice")

    