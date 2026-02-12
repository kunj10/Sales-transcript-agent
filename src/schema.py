from typing import Optional, List
from pydantic import BaseModel, Field


class SalesReport(BaseModel):
    """Output schema for a single call analysis."""

    summary: str = Field(
        description="Short 2-3 line summary of the call - what was discussed and the outcome"
    )

    key_takeaways: List[str] = Field(
        description="""Specific business situations observed during the call.
        Pick all that apply:
        - 'Customer requested callback'
        - 'Customer not interested'
        - 'Using competitor product'
        - 'Customer requested discount/offer'
        - 'Customer agreed to renew'
        - 'No purchase intent'
        - 'High purchase intent'
        - 'Pricing discussed'
        - 'Customer needs training/support'
        - 'Feature request/feedback provided'
        - 'Technical issue reported'
        - 'Pricing concerns'
        - 'Payment/billing discussed'
        - 'Busy/Short call'
        You may add other relevant situations not listed here."""
    )

    intent_score: int = Field(
        ge=0,
        le=10,
        description="""Purchase intent on a 0-10 scale:
        0-3 = No interest / Do Not Call
        4-6 = Uncertain / Needs nurturing
        7-10 = High interest / Ready to buy
        Base this on explicit customer statements and overall tone."""
    )

    recommendation: str = Field(
        description="""One clear next-step for the sales team.
        Be specific - include timing, channel, or offer where relevant.
        Examples: 'Schedule callback Tuesday 11 AM',
        'Mark as DNC - switched to Tally', 'Send payment link via WhatsApp'."""
    )

    notes: Optional[str] = Field(
        default=None,
        description="Any extra context worth noting - callback times, competitor names, "
                    "special conditions. Leave empty if nothing to add."
    )
