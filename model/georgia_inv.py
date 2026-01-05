from pydantic import BaseModel
from typing import Literal, Optional, List, Dict, Any
from pydantic import Field

class InvoiceLineItem(BaseModel):
    """
    Represents the main product lines (e.g., rows 211, 212, 213).
    """
    line_no: Optional[str] = Field(None, description="Line number, e.g., '211'")
    product_code: Optional[str] = Field(None, description="e.g., '00497022'")
    upc: Optional[str] = Field(None, description="Universal Product Code")
    case_quantity: Optional[int] = Field(None, description="Value under CASE column")
    bottle_quantity: Optional[int] = Field(None, description="Value under BOTTLE column")
    size: Optional[str] = Field(None, description="e.g., '1.5L'")
    pack: Optional[str] = Field(None, description="Pack size, often found under Size, e.g., '6'")
    description: Optional[str] = Field(None, description="Product name")
    unit_price: Optional[float] = None
    discount: Optional[float] = None
    net_bottle_price: Optional[float] = None
    net_amount: Optional[float] = None

class SummaryCategoryRow(BaseModel):
    """
    Represents the small breakdown table at the bottom right.
    Columns: SUMMARY (Bottles/Cases), LITERS, DESCRIPTION, LOCAL TAX, NET AMOUNT.
    """
    bottles: Optional[int] = Field(None, description="Count from the BOTTLES column in the summary section")
    cases: Optional[int] = Field(None, description="Count from the CASES column in the summary section")
    liters: Optional[float] = Field(None, description="Volume from the LITERS column")
    category_description: Optional[str] = Field(None, description="e.g., 'LIQUOR', 'WINE', 'BEER', 'SALES TAX'")
    local_tax: Optional[float] = Field(None, description="Value from LOCAL TAX column")
    net_amount: Optional[float] = Field(None, description="Value from NET AMOUNT column")

class Invoice(BaseModel):
    """
    Represents the entire Invoice document.
    """
    # --- Distributor Info ---
    distributor_name: Optional[str] = None
    distributor_address: Optional[str] = None
    city: Optional[str] = None
    country: Optional[str] = None
    distributor_phone: Optional[str] = None
    distributor_state_permit_no: Optional[str] = None
    distributor_support_no: Optional[str] = None
    
    # --- Customer/Sold To Info ---
    sold_to_name: Optional[str] = None
    sold_to_address: Optional[str] = None
    sold_to_phone: Optional[str] = None
    customer_account_no: Optional[str] = None
    
    # --- Invoice Details ---
    invoice_no: Optional[str] = Field(None, description="e.g., D911282")
    invoice_date: Optional[str] = Field(None, description="e.g., 11 15 23")
    page_no: Optional[str] = None
    customer_purchase_order_no: Optional[str] = Field(None, description="e.g., Inv 3")
    route_no: Optional[str] = None
    
    # --- Salesman & License Info (Top Right Table) ---
    salesman_liquor: Optional[str] = None
    salesman_wine: Optional[str] = None
    salesman_beer: Optional[str] = None
    salesman_misc: Optional[str] = None
    license_liquor: Optional[str] = None
    license_wine: Optional[str] = None
    license_beer: Optional[str] = None
    
    # --- Main Data ---
    special_instructions: Optional[str] = None
    items: List[InvoiceLineItem] = Field(default_factory=list, description="List of product line items")
    
    # --- The Small Summary Table ---
    summary_breakdown: List[SummaryCategoryRow] = Field(
        default_factory=list, 
        description="List of rows from the bottom-right summary table (Liquor, Wine, etc.)"
    )
    
    # --- Footer / Grand Totals ---
    total_bottles_footer: Optional[str] = Field(None, description="e.g., '1698 BT' at the bottom")
    total_each_footer: Optional[str] = Field(None, description="e.g., '1698 EA' at the bottom")
    total_net_amount_due: Optional[float] = Field(None, description="The final 'PAY THIS AMOUNT' or TOTAL figure (12810.86)")



