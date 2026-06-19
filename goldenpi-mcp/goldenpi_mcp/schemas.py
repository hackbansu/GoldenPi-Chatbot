"""Response schemas for GoldenPi MCP tools.

These models are used by FastMCP to generate tool output schemas. All models
use ``extra="allow"`` so that fields added by the upstream API in the future
are preserved rather than rejected.
"""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class CreditRatingEntry(BaseModel):
    """A credit rating from a specific agency.

    The agency name is the object key (e.g. ``{"ICRA": "A"}``), so this model
    allows arbitrary extra fields instead of hard-coding agency names.
    """

    model_config = ConfigDict(extra="allow")


class TenureSlab(BaseModel):
    """A tenure/pricing slab for a bond, typically returned by the list tool."""

    model_config = ConfigDict(extra="allow")

    ytc: float | None = Field(None, description="Yield to call for this slab (%).")
    ytm: float | None = Field(None, description="Yield to maturity for this slab (%).")
    ytmc: float | None = Field(
        None, description="Yield to maturity/call for this slab (%)."
    )
    price: float | None = Field(None, description="Price per 100 face value.")
    minUnits: int | None = Field(None, description="Minimum units required.")
    minLotSize: int | None = Field(None, description="Minimum lot size (INR).")
    tenureDate: str | None = Field(None, description="Tenure end date.")
    tenureDays: int | None = Field(None, description="Tenure in days.")
    currentYield: float | None = Field(None, description="Current yield (%).")
    earlyExitYield: float | None = Field(
        None, description="Early-exit yield (%), if applicable."
    )
    settlementDate: str | None = Field(None, description="Settlement date.")
    accruedInterest: float | None = Field(None, description="Accrued interest.")
    principalAmount: float | None = Field(None, description="Principal amount.")
    settlementAmount: float | None = Field(None, description="Settlement amount.")
    perUnitPrincipalAmount: float | None = Field(
        None, description="Principal amount per unit."
    )


class Bond(BaseModel):
    """A single bond or fixed-income instrument returned by GoldenPi."""

    model_config = ConfigDict(extra="allow")

    # Identity / classification
    gpiId: str | None = Field(None, description="GoldenPi instrument identifier.")
    name: str | None = Field(None, description="Display name of the instrument.")
    isin: str | None = Field(
        None, description="International Securities Identification Number."
    )
    assetClass: str | None = Field(
        None, description="Asset class, e.g. NCD, NCD-IPO, GSEC."
    )
    issuerId: str | None = Field(None, description="GoldenPi issuer identifier.")
    issuerLogoPath: str | None = Field(
        None, description="URL to the issuer logo image."
    )
    resultType: str | None = Field(
        None, description="Result type, e.g. instrument or issuer."
    )

    # Yield / coupon
    coupon: float | None = Field(None, description="Coupon rate (%).")
    couponType: str | None = Field(None, description="Coupon type, e.g. FIXED.")
    ytmc: float | None = Field(None, description="Yield to maturity/call (%).")
    ytm: float | None = Field(None, description="Yield to maturity (%).")
    ytc: float | None = Field(None, description="Yield to call (%).")
    maxYield: str | float | None = Field(
        None, description="Maximum yield returned as a number or formatted string."
    )

    # Tenure / dates
    tenureDays: int | None = Field(None, description="Tenure in days.")
    tenureMonth: int | None = Field(None, description="Tenure in months.")
    maturityDate: str | None = Field(None, description="Maturity date.")
    callDate: str | None = Field(None, description="Call date, if applicable.")
    callOrPutOption: str | None = Field(
        None, description="Call/Put option indicator, e.g. CALL."
    )
    pipFreq: int | None = Field(
        None, description="Interest payment frequency in months."
    )
    lockinMonths: int | None = Field(
        None, description="Lock-in period in months, if any."
    )

    # Pricing / lots
    price: float | None = Field(None, description="Current price.")
    minLotSize: int | None = Field(None, description="Minimum lot size.")
    settlementAmount: float | None = Field(None, description="Settlement amount.")
    stagFaceValue: str | None = Field(
        None, description="Face value per unit as a formatted string."
    )
    trancheId: str | None = Field(None, description="Tranche identifier.")
    discountPrice: float | None = Field(None, description="Discount price, if any.")

    # Ratings / metadata
    sortedCreditRating: list[CreditRatingEntry] | None = Field(
        None, description="Credit ratings grouped by agency."
    )
    customTags: str | None = Field(
        None, description="Comma-separated marketing tags, if any."
    )

    # Offer / IPO flags
    nriEligible: int | None = Field(None, description="NRI eligibility flag.")
    loanEligible: int | None = Field(None, description="Loan eligibility flag.")
    afterMarketOrder: int | None = Field(
        None, description="After-market order availability flag."
    )
    bondOfferType: str | None = Field(None, description="Bond offer type.")
    colorPriority: str | None = Field(
        None, description="UI color-priority indicator."
    )
    soldPercentage: float | None = Field(
        None, description="Percentage of the offer already sold."
    )
    ipoOpenDate: str | None = Field(None, description="IPO open date, if applicable.")
    ipoCloseDate: str | None = Field(
        None, description="IPO close date, if applicable."
    )
    ipoEarlyClosureDate: str | None = Field(
        None, description="IPO early-closure date, if applicable."
    )
    sgbStatus: Any | None = Field(
        None, description="Sovereign Gold Bond status, if applicable."
    )
    seniorCitizen: Any | None = Field(
        None, description="Senior-citizen related data, if any."
    )

    # List-only nested data
    tenureSlabs: list[TenureSlab] | None = Field(
        None, description="Available tenure/pricing slabs."
    )
    discountSlabs: Any | None = Field(
        None, description="Discount slab details, if any."
    )

    url: str | None = Field(
        None, description="Canonical GoldenPi bond page URL."
    )


class ListBondsResponse(BaseModel):
    """Response from the ``goldenpi_list_bonds`` tool."""

    totalCount: int = Field(
        description="Total number of bonds matching the filters across all pages."
    )
    filteredCount: int = Field(
        description="Number of bonds matching the filters in the current result set."
    )
    hasMore: bool = Field(
        description="True if additional pages of results may be available."
    )
    bonds: list[Bond] = Field(
        description="List of bond instruments returned for this page."
    )


class SearchBondsResponse(BaseModel):
    """Response from the ``goldenpi_search_bonds`` tool."""

    count: int = Field(description="Number of bonds returned in this response.")
    hasMore: bool = Field(
        description="True if additional pages of results may be available."
    )
    bonds: list[Bond] = Field(
        description="List of bond instruments matching the search query."
    )


class Issuer(BaseModel):
    """Issuer profile returned by the bond-details tool.

    This merges the issuer fields present in ``/v0/bonds/overview`` with the
    richer company profile from ``/v0/bonds/issuer/details``.
    """

    model_config = ConfigDict(extra="allow")

    id: str | None = Field(None, description="GoldenPi issuer identifier.")
    name: str | None = Field(None, description="Issuer name.")
    issuerName: str | None = Field(None, description="Issuer name from overview.")
    logoUrl: str | None = Field(None, description="Issuer logo URL.")
    issuerLogoPath: str | None = Field(
        None, description="Raw issuer logo path from overview."
    )
    headOffice: str | None = Field(None, description="Issuer head office.")
    issuerHeadOffice: str | None = Field(
        None, description="Issuer head office from overview."
    )
    type: str | None = Field(None, description="Issuer type, e.g. Corporate.")
    issuerType: str | None = Field(None, description="Issuer type from overview.")
    industryCateg: str | None = Field(None, description="Industry category.")
    currentMdCeo: str | None = Field(None, description="Current MD / CEO.")
    issuerCurrentCEO: str | None = Field(
        None, description="Current MD / CEO from overview."
    )
    annualRevenue: str | None = Field(None, description="Annual revenue.")
    issuerAnualRevenue: str | None = Field(
        None, description="Annual revenue from overview."
    )
    companyOverview: str | None = Field(None, description="Company overview (HTML).")
    issuerCompanyOverview: str | None = Field(
        None, description="Company overview from overview endpoint."
    )
    yearOfInception: str | None = Field(None, description="Year of inception.")
    issuerYearOfInception: str | None = Field(
        None, description="Year of inception from overview."
    )
    issuerAnalysis: Any | None = Field(None, description="Issuer analysis object.")
    issuerNews: str | None = Field(None, description="Issuer news (HTML).")
    issuerSlug: str | None = Field(None, description="Issuer slug.")
    executiveSummary: str | None = Field(None, description="Executive summary.")


class PurchaseDetail(BaseModel):
    """Purchase/pricing detail for a bond."""

    model_config = ConfigDict(extra="allow")

    isin: str | None = Field(None, description="ISIN.")
    cleanPrice: float | None = Field(None, description="Clean price.")
    ytmc: float | None = Field(None, description="Yield to maturity/call (%).")
    ytm: float | None = Field(None, description="Yield to maturity (%).")
    ytc: float | None = Field(None, description="Yield to call (%).")
    ytp: float | None = Field(None, description="Yield to put (%).")
    annualYield: float | None = Field(None, description="Annual yield (%).")
    markup: float | None = Field(None, description="Markup.")
    minLotSize: int | None = Field(None, description="Minimum lot size.")
    lotMultiple: int | None = Field(None, description="Lot multiple.")
    settlementDate: str | None = Field(None, description="Settlement date.")
    accruedInterest: float | None = Field(None, description="Accrued interest.")
    principalAmount: float | None = Field(None, description="Principal amount.")
    settlementAmount: float | None = Field(None, description="Settlement amount.")
    averageInterest: float | None = Field(None, description="Average interest.")
    totalReturns: float | None = Field(None, description="Total returns.")
    totalInterest: float | None = Field(None, description="Total interest.")
    price: float | None = Field(None, description="Price.")
    callDate: str | None = Field(None, description="Call date.")
    maturityDate: str | None = Field(None, description="Maturity date.")


class CashFlowScheduleItem(BaseModel):
    """A single cash-flow schedule entry."""

    model_config = ConfigDict(extra="allow")

    date: str | None = Field(None, description="Schedule date.")
    ipPayment: float | None = Field(None, description="Interest payment amount.")
    earlyExit: bool | None = Field(None, description="Early-exit flag.")
    redemptionPercentage: float | None = Field(
        None, description="Redemption percentage."
    )
    redemptionValue: float | None = Field(None, description="Redemption value.")
    shutPeriod: bool | None = Field(None, description="Shut-period flag.")
    postTaxIp: float | None = Field(None, description="Post-tax interest payment.")


class CashFlow(BaseModel):
    """Cash-flow schedule returned by POST /v0/bonds/cash-flow."""

    model_config = ConfigDict(extra="allow")

    ipSchedule: list[CashFlowScheduleItem] = Field(
        default_factory=list, description="Interest/principal schedule entries."
    )
    isStaggeredMaturityBond: bool = Field(
        False, description="True if the bond has staggered maturity payouts."
    )
    pdfString: str | None = Field(
        None, description="Base64 PDF payload when downloadAs=pdf is requested."
    )
    name: str | None = Field(None, description="Bond name included in PDF downloads.")


class SimilarBond(BaseModel):
    """A similar-bond entry returned by the secondary-similar-bonds endpoint."""

    model_config = ConfigDict(extra="allow")

    isin: str | None = Field(None, description="ISIN.")
    gpiId: str | None = Field(None, description="GoldenPi instrument identifier.")
    name: str | None = Field(None, description="Bond name.")
    assetClass: str | None = Field(None, description="Asset class.")
    ytmc: float | None = Field(None, description="Yield to maturity/call (%).")
    logoUrl: str | None = Field(None, description="Issuer logo URL.")
    settlementAmount: float | None = Field(None, description="Settlement amount.")
    pipFreq: int | str | None = Field(
        None, description="Interest payment frequency in months."
    )
    sortedCreditRating: list[CreditRatingEntry] | None = Field(
        None, description="Credit ratings grouped by agency."
    )
    sortedCrAndOutlook: list[CreditRatingEntry] | None = Field(
        None, description="Credit ratings with outlook grouped by agency."
    )
    faceValue: int | None = Field(None, description="Face value.")
    price: float | None = Field(None, description="Current price.")
    tenureDays: int | None = Field(None, description="Tenure in days.")
    tenureSlabs: list[TenureSlab] | None = Field(None, description="Tenure slabs.")
    discountSlabs: Any | None = Field(None, description="Discount slabs, if any.")
    url: str | None = Field(
        None, description="Canonical GoldenPi bond page URL."
    )


class RepaymentDetails(BaseModel):
    """Repayment track-record summary for an issuer."""

    model_config = ConfigDict(extra="allow")

    amount: float | None = Field(None, description="Repayment amount.")
    noOfInvestors: int | None = Field(None, description="Number of investors.")
    repaymentsOnTime: float | None = Field(
        None, description="Percentage of repayments made on time."
    )
    defaultPercentage: float | None = Field(
        None, description="Default percentage, if available."
    )
    totalInvestmentAmount: float | None = Field(
        None, description="Total investment amount tracked."
    )
    showInvestmentAmount: bool | None = Field(
        None, description="Whether the investment amount should be shown."
    )


class FinancialMetric(BaseModel):
    """A named financial metric with year-keyed chart values."""

    model_config = ConfigDict(extra="allow")

    name: str | None = Field(None, description="Metric name, e.g. Revenue.")
    charts: dict[str, float | int] | None = Field(
        None, description="Year-keyed numeric values."
    )


class RatioAnalysisItem(BaseModel):
    """A single ratio-analysis metric for an issuer."""

    model_config = ConfigDict(extra="allow")

    title: str | None = Field(None, description="Ratio title.")
    benchmark: str | None = Field(None, description="Benchmark guidance.")
    assessment: str | None = Field(None, description="Assessment, e.g. Good/Risky.")
    description: str | None = Field(None, description="Description of the ratio.")
    charts: dict[str, float | int | str] | None = Field(
        None, description="Year-keyed numeric values."
    )


class KeyFactors(BaseModel):
    """Investment strengths, weaknesses, and key factor bullets."""

    model_config = ConfigDict(extra="allow")

    keyFactors: list[str] | None = Field(
        None, description="Top-level key factor bullets."
    )
    strengths: list[str] | None = Field(None, description="Strength bullets.")
    weakness: list[str] | None = Field(None, description="Weakness bullets.")


class ResearchData(BaseModel):
    """Research, financial, and repayment data for an issuer."""

    model_config = ConfigDict(extra="allow")

    repaymentDetails: RepaymentDetails | None = Field(
        None, description="Repayment track-record summary."
    )
    companyFinancialDetails: list[FinancialMetric] | None = Field(
        None, description="Company financial metrics by year."
    )
    companyFinancialLastUpdatedAt: str | None = Field(
        None, description="Last update timestamp for financials."
    )
    subscriptionDetails: list[Any] | None = Field(
        None, description="Subscription details, if any."
    )
    subscriptionDetailsLastUpdatedAt: str | None = Field(
        None, description="Last update timestamp for subscription data."
    )
    totalSubscriptionRatio: float | int | None = Field(
        None, description="Total subscription ratio."
    )
    ratioAnalysisDetails: list[RatioAnalysisItem] | None = Field(
        None, description="Ratio analysis details."
    )
    keyFactors: KeyFactors | None = Field(None, description="Key strengths/weaknesses.")
    parentCompanyName: str | None = Field(None, description="Parent company name.")


class BondDetailsResponse(BaseModel):
    """Response from the ``goldenpi_get_bond_details`` tool."""

    model_config = ConfigDict(extra="allow")

    instrument: Bond = Field(description="Full instrument details from overview.")
    issuer: Issuer | None = Field(None, description="Merged issuer profile.")
    purchaseDetail: PurchaseDetail | None = Field(
        None, description="Purchase/pricing details."
    )
    cashflow: CashFlow | None = Field(None, description="Cash-flow schedule.")
    similarBonds: list[SimilarBond] | None = Field(
        None, description="Bonds similar to the requested instrument."
    )
    bondsBySameIssuer: list[Bond] | None = Field(
        None, description="Other bonds from the same issuer."
    )
    researchData: ResearchData | None = Field(
        None, description="Issuer research, financial, and repayment data."
    )
