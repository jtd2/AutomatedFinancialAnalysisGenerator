"""
================================================================================
  FINANCIAL STATEMENT ANALYSIS REPORT
  Powered by yfinance | All figures in USD Billions unless noted
================================================================================

  Report Structure (mirrors a professional equity research / FSA report):
  ─────────────────────────────────────────────────────────────────────────
  SECTION 1  │  Company Overview & Market Snapshot
  SECTION 2  │  Income Statement Analysis        (P&L walkdown + margins)
  SECTION 3  │  Balance Sheet Analysis           (assets, liabilities, equity)
  SECTION 4  │  Cash Flow Statement Analysis     (operating / investing / financing)
  SECTION 5  │  Profitability & Efficiency Ratios
  SECTION 6  │  Capital Structure & Cost of Capital  (WACC)
  SECTION 7  │  Intrinsic Valuation — DCF        (Gordon Growth Model)
  SECTION 8  │  DCF Sensitivity Analysis         (WACC × Terminal Growth grid)
  SECTION 9  │  Market-Based Valuation           (Book Value & Peer Multiples)
  SECTION 10 │  Operational Analysis             (Break-Even & Revenue Forecast)
  SECTION 11 │  Valuation Summary & Investment Scorecard
  ─────────────────────────────────────────────────────────────────────────

  Usage:
      python stock_analysis.py
      >>> Enter stock ticker symbol: AAPL

  Dependencies:
      pip install yfinance pandas tabulate
================================================================================
"""

import yfinance as yf
import pandas as pd
from tabulate import tabulate


# ─────────────────────────────────────────────────────────────────────────────
# CONSTANTS  —  rows to retain from each raw yfinance statement
# ─────────────────────────────────────────────────────────────────────────────

INCOME_ROWS = [
    "Total Revenue",
    "Cost Of Revenue",
    "Gross Profit",
    "Operating Income",
    "Net Income",
    "EBITDA",
    "Basic EPS",
]

BALANCE_ROWS = [
    "Total Assets",
    "Total Liabilities Net Minority Interest",
    "Stockholders Equity",
    "Cash And Cash Equivalents",
    "Total Debt",
    "Working Capital",
]

CASHFLOW_ROWS = [
    "Operating Cash Flow",
    "Investing Cash Flow",
    "Financing Cash Flow",
    "Capital Expenditure",
    "Free Cash Flow",
]


# ─────────────────────────────────────────────────────────────────────────────
# SHARED UTILITIES
# ─────────────────────────────────────────────────────────────────────────────

def section_header(number, title):
    """Print a bold section divider consistent with a professional report."""
    print(f"\n{'█'*70}")
    print(f"  SECTION {number}  │  {title}")
    print(f"{'█'*70}")


def sub_header(title):
    print(f"\n{'='*70}")
    print(f"  {title}")
    print(f"{'='*70}")


def filter_rows(df, wanted_rows):
    """Keep only the rows we care about, silently dropping missing ones."""
    available = [r for r in wanted_rows if r in df.index]
    return df.loc[available]


def format_statement(df, statement_name):
    """
    Transpose, convert to USD Billions, round, and pretty-print a
    financial statement DataFrame (income / balance / cash flow).
    """
    df = df.T
    df.index = pd.to_datetime(df.index).year
    df.index.name = "Year"
    df = df / 1_000_000_000
    df = df.round(2)
    df = df.dropna(axis=1, how="all")
    df = df.tail(5)

    sub_header(f"{statement_name}  (USD Billions)")
    print(tabulate(df, headers="keys", tablefmt="pretty", numalign="right"))
    print()


def raw_val(df, row):
    """Pull the most-recent value of a row from a raw yfinance DataFrame (in $B)."""
    try:
        return float(df.loc[row].iloc[0]) / 1e9
    except Exception:
        return None


def get_bs(bs, row):
    """Pull balance-sheet value safely (returns 0.0 if missing)."""
    try:
        return float(bs.loc[row].iloc[0]) / 1e9
    except Exception:
        return 0.0


# ─────────────────────────────────────────────────────────────────────────────
# SECTION 1 — COMPANY OVERVIEW & MARKET SNAPSHOT
# ─────────────────────────────────────────────────────────────────────────────

def section_1_company_overview(ticker, ticker_symbol):
    """
    Pull key descriptive and market data from yfinance .info and display
    a one-page company snapshot — the opening page of any FSA report.
    """
    section_header(1, "COMPANY OVERVIEW & MARKET SNAPSHOT")

    info = ticker.info

    name        = info.get("longName", ticker_symbol)
    sector      = info.get("sector", "N/A")
    industry    = info.get("industry", "N/A")
    country     = info.get("country", "N/A")
    exchange    = info.get("exchange", "N/A")
    currency    = info.get("currency", "USD")
    website     = info.get("website", "N/A")
    employees   = info.get("fullTimeEmployees", "N/A")
    description = info.get("longBusinessSummary", "")

    price       = info.get("currentPrice", 0)
    mkt_cap     = info.get("marketCap", 0) / 1e9
    week52_hi   = info.get("fiftyTwoWeekHigh", 0)
    week52_lo   = info.get("fiftyTwoWeekLow", 0)
    avg_vol     = info.get("averageVolume", 0)
    beta        = info.get("beta", "N/A")
    div_yield   = info.get("dividendYield", None)
    pe_trail    = info.get("trailingPE", None)
    eps_trail   = info.get("trailingEps", None)
    shares_out  = info.get("sharesOutstanding", 0)

    print(f"\n  {name}  ({ticker_symbol})  —  {exchange}  |  {currency}")
    print(f"  {sector}  ›  {industry}  |  {country}")
    print(f"  {website}")
    if description:
        summary = description[:300].rsplit(" ", 1)[0] + " …"
        print(f"\n  Business Summary:\n  {summary}")

    print()
    print(tabulate([
        ["Current Price",         f"${price:.2f}"],
        ["Market Cap",            f"${mkt_cap:.2f}B"],
        ["Shares Outstanding",    f"{shares_out:,}"],
        ["52-Week High",          f"${week52_hi:.2f}"],
        ["52-Week Low",           f"${week52_lo:.2f}"],
        ["Avg Daily Volume",      f"{avg_vol:,}"],
        ["Beta (5Y Monthly)",     f"{beta}"],
        ["Trailing P/E",          f"{pe_trail:.2f}x" if pe_trail else "N/A"],
        ["Trailing EPS",          f"${eps_trail:.2f}" if eps_trail else "N/A"],
        ["Dividend Yield",        f"{div_yield*100:.2f}%" if div_yield else "—"],
        ["Full-Time Employees",   f"{employees:,}" if isinstance(employees, int) else employees],
    ], tablefmt="pretty", colalign=("left", "right")))
    print()

    return info, price, shares_out


# ─────────────────────────────────────────────────────────────────────────────
# SECTION 2 — INCOME STATEMENT ANALYSIS
# ─────────────────────────────────────────────────────────────────────────────

def section_2_income_statement(ticker):
    """
    Display the multi-year income statement, then walk down from Revenue to
    Net Income showing margins at each step — the P&L Proxy used in FSA reports.

    Flow:  Revenue → Gross Profit → EBIT → EBITDA → Pretax → Net Income
    """
    section_header(2, "INCOME STATEMENT ANALYSIS")

    inc_raw = ticker.income_stmt
    income  = filter_rows(inc_raw, INCOME_ROWS)
    format_statement(income, "INCOME STATEMENT")

    # ── P&L Walkdown ──────────────────────────────────────────────────────────
    sub_header("P&L WALKDOWN  (Most Recent Fiscal Year)")

    revenue          = raw_val(inc_raw, "Total Revenue")
    cost_of_revenue  = raw_val(inc_raw, "Cost Of Revenue")
    gross_profit     = raw_val(inc_raw, "Gross Profit")
    operating_income = raw_val(inc_raw, "Operating Income")
    ebitda           = raw_val(inc_raw, "EBITDA")
    interest_expense = raw_val(inc_raw, "Interest Expense")
    pretax_income    = raw_val(inc_raw, "Pretax Income")
    tax_provision    = raw_val(inc_raw, "Tax Provision")
    net_income       = raw_val(inc_raw, "Net Income")

    def pct(val, base):
        return f"{(val / base * 100):.1f}%" if val and base else "N/A"

    def fmt(val):
        return f"${val:.2f}B" if val is not None else "N/A"

    walkdown_rows = [
        ["Total Revenue",              fmt(revenue),          "100.0%"],
        ["  Less: Cost of Revenue",    fmt(cost_of_revenue),  pct(cost_of_revenue, revenue)],
        ["  Gross Profit",             fmt(gross_profit),     pct(gross_profit, revenue)],
        ["  Operating Income (EBIT)",  fmt(operating_income), pct(operating_income, revenue)],
        ["  EBITDA",                   fmt(ebitda),           pct(ebitda, revenue)],
        ["  Less: Interest Expense",   fmt(interest_expense), pct(interest_expense, revenue)],
        ["  Pretax Income",            fmt(pretax_income),    pct(pretax_income, revenue)],
        ["  Less: Tax Provision",      fmt(tax_provision),    pct(tax_provision, revenue)],
        ["",                           "",                    ""],
        ["★ Net Income",               fmt(net_income),       pct(net_income, revenue)],
    ]

    if tax_provision and pretax_income and pretax_income != 0:
        eff_tax = abs(tax_provision / pretax_income) * 100
        walkdown_rows.append(["  Effective Tax Rate", f"{eff_tax:.1f}%", ""])

    try:
        revenues    = inc_raw.loc["Total Revenue"].iloc[:3].values / 1e9
        net_incomes = inc_raw.loc["Net Income"].iloc[:3].values    / 1e9
        margins     = [ni / rv * 100 for ni, rv in zip(net_incomes, revenues) if rv]
        avg_margin  = sum(margins) / len(margins)
        walkdown_rows.append(["  3-Yr Avg Net Margin", f"{avg_margin:.1f}%", ""])
    except Exception:
        pass

    print(tabulate(walkdown_rows,
                   headers=["Line Item", "Value ($B)", "% of Revenue"],
                   tablefmt="pretty",
                   colalign=("left", "right", "right")))
    print()

    return income, net_income, revenue, ebitda


# ─────────────────────────────────────────────────────────────────────────────
# SECTION 3 — BALANCE SHEET ANALYSIS
# ─────────────────────────────────────────────────────────────────────────────

def section_3_balance_sheet(ticker):
    """
    Display the multi-year balance sheet, then break out a detailed
    Assets vs. Liabilities schedule — the balance sheet drill-down
    standard in FSA and credit reports.

    Flow:  Total Assets breakdown → Total Liabilities breakdown → Net Worth
    """
    section_header(3, "BALANCE SHEET ANALYSIS")

    bs      = ticker.balance_sheet
    balance = filter_rows(bs, BALANCE_ROWS)
    format_statement(balance, "BALANCE SHEET")

    # ── Detailed Assets & Liabilities Schedule ────────────────────────────────
    sub_header("ASSETS & LIABILITIES SCHEDULE  (Most Recent Period)")

    cash         = get_bs(bs, "Cash And Cash Equivalents")
    short_invest = get_bs(bs, "Other Short Term Investments")
    receivables  = get_bs(bs, "Accounts Receivable")
    inventory    = get_bs(bs, "Inventory")
    ppe          = get_bs(bs, "Net PPE")
    goodwill     = get_bs(bs, "Goodwill")
    intangibles  = get_bs(bs, "Other Intangible Assets")
    total_assets = get_bs(bs, "Total Assets")
    other_assets = max(total_assets - cash - short_invest - receivables
                       - inventory - ppe - goodwill - intangibles, 0)

    acct_payable = get_bs(bs, "Accounts Payable")
    current_debt = get_bs(bs, "Current Debt")
    lt_debt      = get_bs(bs, "Long Term Debt")
    total_liab   = get_bs(bs, "Total Liabilities Net Minority Interest")
    other_liab   = max(total_liab - acct_payable - current_debt - lt_debt, 0)

    net_worth    = total_assets - total_liab
    monthly_cash = cash / 12

    print("  ASSETS")
    print(tabulate([
        ["Cash & Cash Equivalents",           f"${cash:.2f}B"],
        ["Short-Term Investments",            f"${short_invest:.2f}B"],
        ["Accounts Receivable",               f"${receivables:.2f}B"],
        ["Inventory",                         f"${inventory:.2f}B"],
        ["Property, Plant & Equipment (net)", f"${ppe:.2f}B"],
        ["Goodwill",                          f"${goodwill:.2f}B"],
        ["Intangible Assets",                 f"${intangibles:.2f}B"],
        ["Other Assets",                      f"${other_assets:.2f}B"],
        ["─" * 34,                            "─" * 12],
        ["TOTAL ASSETS",                      f"${total_assets:.2f}B"],
        ["  Est. Monthly Cash on Hand",       f"${monthly_cash:.2f}B"],
    ], tablefmt="pretty", colalign=("left", "right")))

    print("\n  LIABILITIES")
    print(tabulate([
        ["Accounts Payable",                  f"${acct_payable:.2f}B"],
        ["Short-Term / Current Debt",         f"${current_debt:.2f}B"],
        ["Long-Term Debt",                    f"${lt_debt:.2f}B"],
        ["Other Liabilities",                 f"${other_liab:.2f}B"],
        ["─" * 34,                            "─" * 12],
        ["TOTAL LIABILITIES",                 f"${total_liab:.2f}B"],
    ], tablefmt="pretty", colalign=("left", "right")))

    print(f"\n  ★ Net Worth (Total Assets − Total Liabilities) : ${net_worth:.2f}B\n")

    return balance, total_assets, total_liab, net_worth


# ─────────────────────────────────────────────────────────────────────────────
# SECTION 4 — CASH FLOW STATEMENT ANALYSIS
# ─────────────────────────────────────────────────────────────────────────────

def section_4_cash_flow(ticker):
    """
    Display the multi-year cash flow statement.
    Cash flow is the reality check on reported earnings — FSA reports
    always follow the income statement with this section.

    Flow:  Operating CF → Investing CF → Financing CF → Free Cash Flow
    """
    section_header(4, "CASH FLOW STATEMENT ANALYSIS")

    cf_raw   = ticker.cashflow
    cashflow = filter_rows(cf_raw, CASHFLOW_ROWS)
    format_statement(cashflow, "CASH FLOW STATEMENT")

    # ── FCF Quality Check ─────────────────────────────────────────────────────
    try:
        ocf = float(cf_raw.loc["Operating Cash Flow"].iloc[0]) / 1e9
        fcf = float(cf_raw.loc["Free Cash Flow"].iloc[0])      / 1e9
        cap = float(cf_raw.loc["Capital Expenditure"].iloc[0]) / 1e9
        fcf_conv = (fcf / ocf * 100) if ocf else 0

        sub_header("FCF QUALITY CHECK")
        print(tabulate([
            ["Operating Cash Flow",         f"${ocf:.2f}B", ""],
            ["Capital Expenditure",         f"${cap:.2f}B", ""],
            ["Free Cash Flow",              f"${fcf:.2f}B", ""],
            ["FCF Conversion (FCF / OCF)", f"{fcf_conv:.1f}%",
             "Higher = more of OCF survives capex"],
        ], tablefmt="pretty", colalign=("left", "right", "left")))
        print()
    except Exception:
        pass

    return cashflow


# ─────────────────────────────────────────────────────────────────────────────
# SECTION 5 — PROFITABILITY & EFFICIENCY RATIOS
# ─────────────────────────────────────────────────────────────────────────────

def _margin_ratios(ticker, net_income, revenue):
    """
    MARGIN RATIOS — source: income statement only.
    Measures how well a company converts sales into profit at each cost layer.

    Gross Margin      = Gross Profit / Revenue
                        → profit after COGS; signals pricing power & competitive advantage
    Operating Margin  = Operating Income / Revenue
                        → profit after COGS + OpEx; reflects operational efficiency
    Pretax Margin     = Pretax Income / Revenue
                        → profit after all expenses except taxes; management effectiveness
    Net Profit Margin = Net Income / Revenue
                        → bottom-line profitability after all costs and taxes
    Cash Flow Margin  = Operating Cash Flow / Revenue
                        → how much of each sales dollar becomes real cash
    """
    sub_header("PART A  —  MARGIN RATIOS  (Income Statement derived)")
    print("  Measure a company's ability to convert sales into profit at each cost layer.\n")

    inc_raw = ticker.income_stmt
    cf_raw  = ticker.cashflow

    gross_profit     = raw_val(inc_raw, "Gross Profit")
    operating_income = raw_val(inc_raw, "Operating Income")
    pretax_income    = raw_val(inc_raw, "Pretax Income")
    op_cash_flow     = raw_val(cf_raw,  "Operating Cash Flow")

    def pf(val): return f"{val:.2f}%" if val is not None else "N/A"

    gross_margin    = (gross_profit     / revenue * 100) if gross_profit     and revenue else None
    op_margin       = (operating_income / revenue * 100) if operating_income and revenue else None
    pretax_margin   = (pretax_income    / revenue * 100) if pretax_income    and revenue else None
    net_margin      = (net_income       / revenue * 100) if net_income       and revenue else None
    cf_margin       = (op_cash_flow     / revenue * 100) if op_cash_flow     and revenue else None

    print(tabulate([
        ["Gross Margin",
         pf(gross_margin),
         "Gross Profit / Revenue",
         "Profit after COGS — signals pricing power"],
        ["Operating Margin",
         pf(op_margin),
         "Operating Income / Revenue",
         "Profit after COGS + OpEx — operational efficiency"],
        ["Pretax Margin",
         pf(pretax_margin),
         "Pretax Income / Revenue",
         "Profit after all expenses except taxes"],
        ["Net Profit Margin",
         pf(net_margin),
         "Net Income / Revenue",
         "Bottom-line after all costs and taxes"],
        ["Cash Flow Margin",
         pf(cf_margin),
         "Operating Cash Flow / Revenue",
         "Sales dollars that become real cash"],
    ], headers=["Ratio", "Value", "Formula", "What It Signals"],
       tablefmt="pretty", colalign=("left", "right", "left", "left")))
    print()

    return gross_margin, op_margin, pretax_margin, net_margin, cf_margin


def _return_ratios(ticker, net_income, total_assets, net_worth, wacc=None):
    """
    RETURN RATIOS — source: income statement + balance sheet.
    Evaluate how well a company generates returns on the capital invested in it.

    ROA  = Net Income / Total Assets
           → how efficiently assets are deployed to generate profit
    ROE  = Net Income / Shareholders Equity
           → return earned on shareholders' invested capital
    ROIC = After-Tax Operating Profit / Total Invested Capital
           → return on ALL capital (debt + equity); compared to WACC to assess
             whether the company is creating or destroying value
             (ROIC > WACC = value creation; ROIC < WACC = value destruction)
    """
    sub_header("PART B  —  RETURN RATIOS  (Income Statement + Balance Sheet derived)")
    print("  Evaluate how well a company generates returns on invested capital.\n")

    inc_raw = ticker.income_stmt
    bs      = ticker.balance_sheet

    operating_income = raw_val(inc_raw, "Operating Income")

    # Tax rate for NOPAT (Net Operating Profit After Tax)
    try:
        tax_prov  = abs(float(inc_raw.loc["Tax Provision"].iloc[0]))
        pre_tax   = float(inc_raw.loc["Pretax Income"].iloc[0])
        tax_rate  = tax_prov / pre_tax if pre_tax > 0 else 0.21
    except Exception:
        tax_rate  = 0.21

    # Invested Capital = Total Equity + Total Debt
    try:
        total_debt = float(bs.loc["Total Debt"].iloc[0]) / 1e9
    except Exception:
        total_debt = 0.0
    invested_capital = net_worth + total_debt

    nopat = operating_income * (1 - tax_rate) if operating_income else None

    def pf(val): return f"{val:.2f}%" if val is not None else "N/A"

    roa  = (net_income       / total_assets      * 100) if net_income and total_assets      else None
    roe  = (net_income       / net_worth         * 100) if net_income and net_worth         else None
    roic = (nopat            / invested_capital  * 100) if nopat and invested_capital       else None

    rows = [
        ["Return on Assets  (ROA)",
         pf(roa),
         "Net Income / Total Assets",
         "Efficiency of asset deployment"],
        ["Return on Equity  (ROE)",
         pf(roe),
         "Net Income / Shareholders Equity",
         "Return on shareholders' invested capital"],
        ["Return on Invested Capital (ROIC)",
         pf(roic),
         "NOPAT / (Equity + Debt)",
         "Return on ALL capital sources"],
    ]

    # ROIC vs WACC commentary — the article explicitly states ROIC > WACC = value creation
    if roic is not None and wacc is not None:
        wacc_pct = wacc * 100
        spread   = roic - wacc_pct
        verdict  = "▲ VALUE CREATION" if spread > 0 else "▼ VALUE DESTRUCTION"
        rows += [
            ["", "", "", ""],
            ["WACC (Cost of Capital)",
             pf(wacc_pct),
             "From Section 6",
             "Hurdle rate for value creation"],
            ["ROIC − WACC Spread",
             f"{spread:+.2f}%",
             "ROIC vs WACC",
             verdict],
        ]

    print(tabulate(rows,
                   headers=["Ratio", "Value", "Formula", "What It Signals"],
                   tablefmt="pretty", colalign=("left", "right", "left", "left")))
    print()

    return roa, roe, roic


def section_5_profitability_ratios(ticker, net_income, revenue, ebitda,
                                   total_assets, net_worth, wacc=None):
    """
    SECTION 5 — PROFITABILITY RATIOS
    Per Investopedia, profitability ratios fall into two categories:

    Part A — MARGIN RATIOS (income statement)
        Gross Margin, Operating Margin, Pretax Margin,
        Net Profit Margin, Cash Flow Margin

    Part B — RETURN RATIOS (income statement + balance sheet)
        ROA, ROE, ROIC
        ROIC vs WACC spread signals value creation / destruction

    Positioned after all three financial statements so both income
    statement AND balance sheet inputs are available.
    WACC passed in from Section 6 to enable the ROIC vs WACC comparison.
    """
    section_header(5, "PROFITABILITY RATIOS")
    print("  Per Investopedia: two categories — Margin Ratios and Return Ratios.")
    print("  Margin ratios show how well sales convert to profit at each cost layer.")
    print("  Return ratios show how well the company generates returns for investors.\n")

    gross_margin, op_margin, pretax_margin, net_margin, cf_margin = \
        _margin_ratios(ticker, net_income, revenue)

    roa, roe, roic = \
        _return_ratios(ticker, net_income, total_assets, net_worth, wacc=wacc)


# ─────────────────────────────────────────────────────────────────────────────
# SECTION 6 — CAPITAL STRUCTURE & COST OF CAPITAL (WACC)
# ─────────────────────────────────────────────────────────────────────────────

def section_6_wacc(ticker, risk_free_rate=0.045, equity_risk_premium=0.055):
    """
    Weighted Average Cost of Capital — the bridge from financial statements
    to valuation. Appears before DCF in every professional equity report.

    WACC = (E/V × Re) + (D/V × Rd × [1 − t])

        Re  =  Rf  +  β × ERP          (CAPM)
        Rd  =  Interest Expense / Total Debt
        t   =  Effective Tax Rate
    """
    section_header(6, "CAPITAL STRUCTURE & COST OF CAPITAL  (WACC)")

    info    = ticker.info
    inc_raw = ticker.income_stmt
    bs_raw  = ticker.balance_sheet

    beta         = info.get("beta", 1.0) or 1.0
    price        = info.get("currentPrice", 0)
    shares       = info.get("sharesOutstanding", 0)
    market_cap_b = (price * shares) / 1e9
    cost_equity  = risk_free_rate + beta * equity_risk_premium

    try:
        total_debt_b = float(bs_raw.loc["Total Debt"].iloc[0]) / 1e9
    except Exception:
        total_debt_b = info.get("totalDebt", 0) / 1e9

    try:
        ie = inc_raw.loc["Interest Expense"].iloc[0]
        interest_exp_b = abs(float(ie)) / 1e9
        if pd.isna(interest_exp_b):
            interest_exp_b = 0.0
    except Exception:
        interest_exp_b = 0.0

    cost_debt = interest_exp_b / total_debt_b if total_debt_b > 0 else 0.05
    if pd.isna(cost_debt):
        cost_debt = 0.05

    try:
        tax_prov = abs(float(inc_raw.loc["Tax Provision"].iloc[0]))
        pre_tax  = float(inc_raw.loc["Pretax Income"].iloc[0])
        tax_rate = tax_prov / pre_tax if pre_tax > 0 else 0.21
    except Exception:
        tax_rate = 0.21

    V        = market_cap_b + total_debt_b
    weight_e = market_cap_b / V if V > 0 else 1.0
    weight_d = total_debt_b / V if V > 0 else 0.0
    wacc     = (weight_e * cost_equity) + (weight_d * cost_debt * (1 - tax_rate))

    print(tabulate([
        ["── EQUITY ──",                    "",                                    ""],
        ["Market Cap (E)",                  f"${market_cap_b:.2f}B",              ""],
        ["Beta (β)",                        f"{beta:.2f}",                         ""],
        ["Risk-Free Rate (Rf)",             f"{risk_free_rate*100:.2f}%",          ""],
        ["Equity Risk Premium (ERP)",       f"{equity_risk_premium*100:.2f}%",     ""],
        ["Cost of Equity  Re = Rf+β×ERP",  f"{cost_equity*100:.2f}%",             "CAPM"],
        ["Weight of Equity (E/V)",          f"{weight_e*100:.1f}%",               ""],
        ["",                                "",                                    ""],
        ["── DEBT ──",                      "",                                    ""],
        ["Total Debt (D)",                  f"${total_debt_b:.2f}B",              ""],
        ["Interest Expense",                f"${interest_exp_b:.2f}B",            ""],
        ["Cost of Debt  Rd = Int/Debt",     f"{cost_debt*100:.2f}%",              ""],
        ["Effective Tax Rate",              f"{tax_rate*100:.1f}%",               ""],
        ["After-Tax Cost of Debt",          f"{cost_debt*(1-tax_rate)*100:.2f}%", "Rd × (1−t)"],
        ["Weight of Debt (D/V)",            f"{weight_d*100:.1f}%",               ""],
        ["",                                "",                                    ""],
        ["── RESULT ──",                    "",                                    ""],
        ["★ WACC",                          f"{wacc*100:.2f}%",
         "(E/V × Re) + (D/V × Rd × [1−t])"],
    ], headers=["Component", "Value", "Formula"],
       tablefmt="pretty", colalign=("left", "right", "left")))
    print()

    return wacc, cost_equity, cost_debt, tax_rate


# ─────────────────────────────────────────────────────────────────────────────
# SECTION 7 — INTRINSIC VALUATION: DISCOUNTED CASH FLOW (DCF)
# ─────────────────────────────────────────────────────────────────────────────

def section_7_dcf(latest_fcf, shares_outstanding,
                  wacc=0.10, growth_rate=0.06,
                  terminal_growth_rate=0.03, projection_years=5):
    """
    Two-stage DCF using the Gordon Growth Model for terminal value.

    Stage 1 — Explicit Forecast:
        PV(FCF_t) = FCF_t / (1 + WACC)^t      for t = 1 … N

    Stage 2 — Terminal Value (Gordon Growth):
        TV     = FCF_N × (1 + g) / (WACC − g)
        PV(TV) = TV / (1 + WACC)^N

    Enterprise Value  =  Σ PV(FCF_t)  +  PV(TV)
    Intrinsic Value / Share  =  EV / Shares Outstanding
    """
    section_header(7, "INTRINSIC VALUATION  —  DISCOUNTED CASH FLOW (DCF)")

    print(f"  Formula : TV = FCF × (1+g) / (WACC−g)   [Gordon Growth Model]")
    print(f"{'─'*70}")
    print(f"  Assumptions")
    print(f"    Starting FCF (most recent)  : ${latest_fcf:.2f}B")
    print(f"    WACC (discount rate)        : {wacc*100:.2f}%")
    print(f"    Near-Term FCF Growth (g_st) : {growth_rate*100:.1f}%")
    print(f"    Terminal Growth Rate (g)    : {terminal_growth_rate*100:.1f}%")
    print(f"    Projection Period (N)       : {projection_years} years\n")

    rows         = []
    total_pv_fcf = 0.0
    fcf          = latest_fcf

    for t in range(1, projection_years + 1):
        fcf           = fcf * (1 + growth_rate)
        pv            = fcf / ((1 + wacc) ** t)
        total_pv_fcf += pv
        rows.append([t, f"${fcf:.4f}B", f"${pv:.4f}B"])

    terminal_fcf   = fcf * (1 + terminal_growth_rate)
    terminal_value = terminal_fcf / (wacc - terminal_growth_rate)
    pv_terminal    = terminal_value / ((1 + wacc) ** projection_years)
    ev             = total_pv_fcf + pv_terminal
    iv_per_share   = (ev * 1_000_000_000) / shares_outstanding
    tv_pct         = (pv_terminal / ev * 100) if ev else 0

    print(tabulate(rows,
                   headers=["Year", "Projected FCF", "PV of FCF"],
                   tablefmt="pretty", numalign="right"))

    print(f"\n  ── Terminal Value ───────────────────────────────────────────────")
    print(f"  FCF in Year N                  : ${fcf:.4f}B")
    print(f"  FCF_N × (1 + g)               : ${terminal_fcf:.4f}B")
    print(f"  WACC − g                       : {(wacc-terminal_growth_rate)*100:.2f}%")
    print(f"  Terminal Value                 : ${terminal_value:.2f}B")
    print(f"  PV of Terminal Value           : ${pv_terminal:.2f}B  ({tv_pct:.1f}% of EV)")
    print(f"\n  ── Enterprise Value Build-Up ────────────────────────────────────")
    print(f"  PV of Projected FCFs (Σ)      : ${total_pv_fcf:.2f}B")
    print(f"  PV of Terminal Value           : ${pv_terminal:.2f}B")
    print(f"  Enterprise Value (DCF)         : ${ev:.2f}B")
    print(f"\n  ★ DCF Intrinsic Value / Share  : ${iv_per_share:.2f} USD\n")

    return iv_per_share


# ─────────────────────────────────────────────────────────────────────────────
# SECTION 8 — DCF SENSITIVITY ANALYSIS
# ─────────────────────────────────────────────────────────────────────────────

def section_8_dcf_sensitivity(latest_fcf, shares_outstanding,
                               base_wacc, base_tgr=0.03,
                               growth_rate=0.06, projection_years=5,
                               current_price=None):
    """
    Heatmap sensitivity of DCF intrinsic value to changes in WACC and
    terminal growth rate — two-grid format mirroring S&P and sell-side reports.

    Grid A  —  Base near-term FCF growth
    Grid B  —  Conservative (50% of base) near-term FCF growth
    """
    section_header(8, "DCF SENSITIVITY ANALYSIS")
    print("  Axes: Discount Rate / WACC [rows]  ×  Terminal Growth Rate g [cols]")
    print("  Each cell = implied intrinsic value per share (USD)\n")

    def run_dcf(fcf, wacc, g, tgr, n):
        total_pv = 0.0
        for t in range(1, n + 1):
            fcf       = fcf * (1 + g)
            total_pv += fcf / ((1 + wacc) ** t)
        tv    = fcf * (1 + tgr) / (wacc - tgr)
        pv_tv = tv / ((1 + wacc) ** n)
        return (total_pv + pv_tv) * 1e9 / shares_outstanding

    wacc_steps  = [-0.025, -0.01, 0.0, 0.01, 0.025]
    tgr_steps   = [0.000, 0.015, 0.030, 0.045, 0.060]
    wacc_labels = [f"{(base_wacc + s)*100:.2f}%" for s in wacc_steps]
    tgr_labels  = [f"{t*100:.2f}%" for t in tgr_steps]

    def build_grid(near_g, label):
        print(f"  {label}")
        print(f"  {'─'*66}")
        header = ["Discount Rate (WACC)"] + tgr_labels
        rows   = []
        for wi, ws in enumerate(wacc_steps):
            w   = base_wacc + ws
            row = [wacc_labels[wi]]
            for tgr in tgr_steps:
                if w <= tgr:
                    row.append("  N/A  ")
                else:
                    val = run_dcf(latest_fcf, w, near_g, tgr, projection_years)
                    if wi == 2 and tgr == tgr_steps[2]:
                        row.append(f"[${val:.2f}]")
                    elif (current_price and
                          abs(val - current_price) ==
                          min(abs(run_dcf(latest_fcf, base_wacc + ws2,
                                         near_g, tgr2, projection_years) - current_price)
                              for ws2 in wacc_steps for tgr2 in tgr_steps
                              if (base_wacc + ws2) > tgr2)):
                        row.append(f" ${val:.2f}*")
                    else:
                        row.append(f"  ${val:.2f} ")
            rows.append(row)

        print(tabulate(rows, headers=header, tablefmt="pretty", numalign="right"))
        print(f"  [  ] = Base case  (WACC={base_wacc*100:.2f}%, g={base_tgr*100:.1f}%)")
        if current_price:
            print(f"   *  = Closest cell to current market price (${current_price:.2f})")
        print()

    build_grid(growth_rate,
               f"A.  Base Scenario  (near-term FCF growth = {growth_rate*100:.1f}%)")
    build_grid(growth_rate * 0.5,
               f"B.  Conservative Scenario  "
               f"(near-term FCF growth = {growth_rate*0.5*100:.1f}%)")


# ─────────────────────────────────────────────────────────────────────────────
# SECTION 9 — MARKET-BASED VALUATION: BOOK VALUE & PEER MULTIPLES
# ─────────────────────────────────────────────────────────────────────────────

def section_9_market_valuation(ticker, total_assets, total_liab,
                                shares_outstanding, current_price,
                                net_income, ebitda,
                                peer_pe=28.0, peer_ps=7.0,
                                peer_ev_ebitda=20.0, peer_pfcf=30.0,
                                peer_pb=10.0):
    """
    Two-part market-based valuation block:

    Part A — Book Value Analysis
        BVPS  = (Assets − Liabilities) / Shares
        TBVPS = (Book Value − Goodwill − Intangibles) / Shares
        P/B   = Price / BVPS

    Part B — Relative Valuation (Peer Multiples)
        P/E, P/S, EV/EBITDA, P/FCF, P/B
        Implied price = Peer Multiple × Company's underlying metric

    NOTE: Adjust peer_* arguments to match your sector comparables.
    """
    section_header(9, "MARKET-BASED VALUATION  —  BOOK VALUE & PEER MULTIPLES")

    # ── Part A: Book Value ────────────────────────────────────────────────────
    sub_header("PART A  —  BOOK VALUE ANALYSIS")

    bs_raw      = ticker.balance_sheet
    intangibles = float(bs_raw.loc["Other Intangible Assets"].iloc[0]) / 1e9 \
                  if "Other Intangible Assets" in bs_raw.index else 0.0
    goodwill    = float(bs_raw.loc["Goodwill"].iloc[0]) / 1e9 \
                  if "Goodwill" in bs_raw.index else 0.0

    book_value  = total_assets - total_liab
    tangible_bv = book_value - intangibles - goodwill
    bvps        = (book_value  * 1e9) / shares_outstanding
    tbvps       = (tangible_bv * 1e9) / shares_outstanding
    pb_ratio    = current_price / bvps  if bvps  > 0 else float("inf")
    ptbv_ratio  = current_price / tbvps if tbvps > 0 else float("inf")

    print(tabulate([
        ["Total Assets",                    f"${total_assets:.2f}B"],
        ["Total Liabilities",               f"${total_liab:.2f}B"],
        ["Book Value (Equity)",             f"${book_value:.2f}B"],
        ["Intangible Assets",               f"${intangibles:.2f}B"],
        ["Goodwill",                        f"${goodwill:.2f}B"],
        ["Tangible Book Value",             f"${tangible_bv:.2f}B"],
        ["",                                ""],
        ["Book Value per Share (BVPS)",     f"${bvps:.2f}"],
        ["Tangible Book Value per Share",   f"${tbvps:.2f}"],
        ["Current Stock Price",             f"${current_price:.2f}"],
        ["Price-to-Book (P/B)",             f"{pb_ratio:.2f}x"],
        ["Price-to-Tangible-Book (P/TBV)", f"{ptbv_ratio:.2f}x"],
    ], tablefmt="pretty", colalign=("left", "right")))
    print()

    # ── Part B: Peer Multiples ────────────────────────────────────────────────
    sub_header("PART B  —  RELATIVE VALUATION  (Peer Multiple Analysis)")
    print("  NOTE: Peer multiples are illustrative defaults.")
    print("        Customize peer_* arguments at the call site to match your sector.\n")

    info         = ticker.info
    revenue_b    = info.get("totalRevenue", 0) / 1e9
    fcf_b        = info.get("freeCashflow",  0) / 1e9
    total_debt_b = info.get("totalDebt",     0) / 1e9
    cash_b       = info.get("totalCash",     0) / 1e9
    mkt_cap_b    = (current_price * shares_outstanding) / 1e9
    net_debt_b   = total_debt_b - cash_b
    ev_b         = mkt_cap_b + net_debt_b

    eps           = (net_income * 1e9) / shares_outstanding
    fcf_per_share = (fcf_b     * 1e9) / shares_outstanding if fcf_b else None

    actual_pe       = current_price / eps           if eps > 0        else None
    actual_ps       = mkt_cap_b    / revenue_b      if revenue_b      else None
    actual_evebitda = ev_b         / ebitda         if ebitda         else None
    actual_pfcf     = current_price / fcf_per_share if fcf_per_share  else None
    actual_pb       = current_price / bvps          if bvps > 0       else None

    implied_pe       = peer_pe * eps                                                              if eps           else None
    implied_ps       = (peer_ps * revenue_b * 1e9) / shares_outstanding                          if revenue_b     else None
    implied_evebitda = max((peer_ev_ebitda * ebitda - net_debt_b) * 1e9 / shares_outstanding, 0) if ebitda        else None
    implied_pfcf     = peer_pfcf * fcf_per_share                                                  if fcf_per_share else None
    implied_pb       = peer_pb   * bvps                                                           if bvps > 0      else None

    def fm(v): return f"{v:.2f}x" if v is not None else "N/A"
    def fp(v): return f"${v:.2f}" if v is not None else "N/A"

    print(tabulate([
        ["P/E",       fm(peer_pe),        fm(actual_pe),       fp(implied_pe)],
        ["P/S",       fm(peer_ps),        fm(actual_ps),       fp(implied_ps)],
        ["EV/EBITDA", fm(peer_ev_ebitda), fm(actual_evebitda), fp(implied_evebitda)],
        ["P/FCF",     fm(peer_pfcf),      fm(actual_pfcf),     fp(implied_pfcf)],
        ["P/B",       fm(peer_pb),        fm(actual_pb),       fp(implied_pb)],
    ], headers=["Multiple", "Peer Avg", "Company Actual", "Implied Price"],
       tablefmt="pretty", colalign=("left", "right", "right", "right")))

    implied_list = [v for v in [implied_pe, implied_ps, implied_evebitda,
                                 implied_pfcf, implied_pb] if v]
    avg_implied  = sum(implied_list) / len(implied_list) if implied_list else None

    print(f"\n  Current Stock Price           : ${current_price:.2f} USD")
    if avg_implied:
        diff  = ((avg_implied / current_price) - 1) * 100
        arrow = "▲" if diff >= 0 else "▼"
        print(f"  Avg Implied Price (peers)     : ${avg_implied:.2f} USD  "
              f"{arrow} {abs(diff):.1f}% vs current")
    print()

    return bvps, avg_implied


# ─────────────────────────────────────────────────────────────────────────────
# SECTION 10 — OPERATIONAL ANALYSIS: BREAK-EVEN & REVENUE FORECAST
# ─────────────────────────────────────────────────────────────────────────────

def section_10_operational_analysis(ticker,
                                    projection_years=3,
                                    revenue_growth_rate=0.06):
    """
    Break-Even Analysis and forward Revenue Forecast — the operational
    section of an FSA report that connects accounting to business economics.

    Break-Even Revenue = Fixed Costs / Gross Margin %
    Fixed Costs ≈ Total Operating Costs − Cost of Revenue  (SG&A, R&D, D&A)
    Safety Margin = Actual Revenue − Break-Even Revenue
    """
    section_header(10, "OPERATIONAL ANALYSIS  —  BREAK-EVEN & REVENUE FORECAST")

    inc = ticker.income_stmt

    def get(row):
        try:
            return float(inc.loc[row].iloc[0]) / 1e9
        except Exception:
            return 0.0

    revenue          = get("Total Revenue")
    cost_of_revenue  = get("Cost Of Revenue")
    gross_profit     = get("Gross Profit")
    operating_income = get("Operating Income")

    fixed_costs         = (revenue - operating_income) - cost_of_revenue
    gross_margin_pct    = gross_profit / revenue if revenue else 0
    variable_cost_ratio = cost_of_revenue / revenue if revenue else 0
    break_even_rev      = fixed_costs / gross_margin_pct if gross_margin_pct else float("inf")
    safety_margin       = revenue - break_even_rev
    safety_pct          = (safety_margin / revenue * 100) if revenue else 0

    sub_header("BREAK-EVEN ANALYSIS")
    print(tabulate([
        ["Gross Margin %",         f"{gross_margin_pct*100:.1f}%"],
        ["Variable Cost Ratio",    f"{variable_cost_ratio*100:.1f}%"],
        ["Approx. Fixed Costs",    f"${fixed_costs:.2f}B"],
        ["★ Break-Even Revenue",   f"${break_even_rev:.2f}B"],
        ["Latest Actual Revenue",  f"${revenue:.2f}B"],
        ["Safety Margin",          f"${safety_margin:.2f}B  ({safety_pct:.1f}% above break-even)"],
    ], tablefmt="pretty", colalign=("left", "right")))

    sub_header(f"3-YEAR REVENUE FORECAST  (growth rate: {revenue_growth_rate*100:.1f}% p.a.)")
    forecast_rows = []
    proj_rev = revenue
    for yr in range(1, projection_years + 1):
        proj_rev  *= (1 + revenue_growth_rate)
        above_be   = proj_rev - break_even_rev
        status     = "✔ Above B/E" if proj_rev >= break_even_rev else "✘ Below B/E"
        forecast_rows.append([
            f"Year +{yr}",
            f"${proj_rev:.2f}B",
            f"${break_even_rev:.2f}B",
            f"${above_be:.2f}B",
            status,
        ])

    print(tabulate(forecast_rows,
                   headers=["Period", "Proj. Revenue", "Break-Even",
                             "Safety Margin", "Status"],
                   tablefmt="pretty",
                   colalign=("left", "right", "right", "right", "left")))
    print()

    return break_even_rev, safety_margin


# ─────────────────────────────────────────────────────────────────────────────
# SECTION 11 — VALUATION SUMMARY & INVESTMENT SCORECARD
# ─────────────────────────────────────────────────────────────────────────────

def section_11_valuation_summary(current_price, dcf_price,
                                  bvps, avg_implied_price):
    """
    Closing summary table — the final page of every equity research report.
    Compares all three valuation methodologies against the current market price.

    Methods:
        DCF Intrinsic Value      — forward-looking, cash-flow based
        Book Value per Share     — asset-based floor
        Peer-Avg Relative Value  — market-consensus multiple
    """
    section_header(11, "VALUATION SUMMARY  &  INVESTMENT SCORECARD")

    def vs_mkt(implied):
        if implied is None:
            return "N/A"
        diff  = ((implied / current_price) - 1) * 100
        arrow = "▲ UPSIDE" if diff >= 0 else "▼ DOWNSIDE"
        return f"{arrow} {abs(diff):.1f}%"

    print(tabulate([
        ["DCF Intrinsic Value",
         f"${dcf_price:.2f}",       vs_mkt(dcf_price),       "Forward-looking (FCF-based)"],
        ["Book Value per Share",
         f"${bvps:.2f}",            vs_mkt(bvps),            "Asset-based floor"],
        ["Peer-Avg Relative Value",
         f"${avg_implied_price:.2f}" if avg_implied_price else "N/A",
         vs_mkt(avg_implied_price), "Market-consensus multiples"],
        ["─"*26, "─"*10, "─"*18, "─"*30],
        ["Current Market Price",
         f"${current_price:.2f}",   "—",                     "Reference price"],
    ], headers=["Method", "Implied Price", "vs Market", "Basis"],
       tablefmt="pretty", colalign=("left", "right", "left", "left")))

    # ── Key Signals ───────────────────────────────────────────────────────────
    signals = []
    if dcf_price and dcf_price > current_price:
        signals.append("DCF suggests undervaluation vs. market price")
    elif dcf_price:
        signals.append("DCF suggests overvaluation vs. market price")

    if avg_implied_price and avg_implied_price > current_price:
        signals.append("Peer multiples suggest undervaluation")
    elif avg_implied_price:
        signals.append("Peer multiples suggest overvaluation")

    if bvps and current_price < bvps * 1.5:
        signals.append("Trading at a reasonable multiple to book value")
    elif bvps:
        signals.append("Trading at a significant premium to book value")

    if signals:
        print("\n  Key Signals:")
        for s in signals:
            print(f"    •  {s}")

    print(f"\n  NOTE: This report is for informational purposes only and does")
    print(f"        not constitute investment advice. Verify all figures")
    print(f"        independently before making investment decisions.\n")


# ─────────────────────────────────────────────────────────────────────────────
# MAIN ORCHESTRATOR
# ─────────────────────────────────────────────────────────────────────────────

def run_analysis(ticker_symbol):
    """
    Execute the full 11-section financial statement analysis report
    in the canonical order used by equity research analysts:

        1  Company Overview          →  who are we analysing?
        2  Income Statement          →  how much did they earn?
        3  Balance Sheet             →  what do they own and owe?
        4  Cash Flow                 →  is the income real cash?
        5  Profitability Ratios      →  how efficient are they?
        6  WACC                      →  what is the cost of capital?
        7  DCF Valuation             →  what are future CFs worth today?
        8  DCF Sensitivity           →  how robust is that estimate?
        9  Book & Peer Multiples     →  what does the market say?
        10 Break-Even & Forecast     →  when do they cover costs?
        11 Summary & Scorecard       →  buy / hold / sell signal?
    """
    ticker_symbol = ticker_symbol.strip().upper()
    ticker        = yf.Ticker(ticker_symbol)

    info = ticker.info
    if not info or (info.get("regularMarketPrice") is None
                    and info.get("currentPrice") is None):
        print(f"\n  ✘ Could not find data for '{ticker_symbol}'. "
              "Please check the symbol and try again.\n")
        return

    print(f"\n{'█'*70}")
    print(f"  FINANCIAL STATEMENT ANALYSIS REPORT")
    print(f"  Ticker : {ticker_symbol}")
    print(f"  All monetary figures in USD Billions unless otherwise stated")
    print(f"{'█'*70}")

    # ── Section 1: Company Overview ───────────────────────────────────────────
    info, current_price, shares_outstanding = section_1_company_overview(
        ticker, ticker_symbol
    )

    # ── Section 2: Income Statement ───────────────────────────────────────────
    # Provides: net_income, revenue, ebitda — inputs for ratios & valuation
    income, net_income, revenue, ebitda = section_2_income_statement(ticker)

    # ── Section 3: Balance Sheet ──────────────────────────────────────────────
    # Provides: total_assets, total_liab, net_worth — inputs for ratios & valuation
    balance, total_assets, total_liab, net_worth = section_3_balance_sheet(ticker)

    # ── Section 4: Cash Flow Statement ───────────────────────────────────────
    # Confirms earnings quality; FCF extracted below for DCF
    cashflow = section_4_cash_flow(ticker)

    # ── Section 6: Capital Structure & WACC ──────────────────────────────────
    # Run before Section 5 so WACC is available for the ROIC vs WACC spread
    wacc, cost_equity, cost_debt, tax_rate = section_6_wacc(
        ticker,
        risk_free_rate      = 0.045,   # ← adjust to current 10-yr Treasury yield
        equity_risk_premium = 0.055,   # ← long-run US ERP (~5–6%)
    )
    wacc_for_dcf = 0.10 if pd.isna(wacc) else wacc

    # ── Section 5: Profitability Ratios ───────────────────────────────────────
    # Called after Section 6 so WACC is available for the ROIC vs WACC spread
    section_5_profitability_ratios(
        ticker, net_income, revenue, ebitda, total_assets, net_worth,
        wacc=wacc_for_dcf
    )

    # Extract latest FCF (in $B) for valuation sections
    try:
        latest_fcf = float(ticker.cashflow.loc["Free Cash Flow"].iloc[0]) / 1e9
    except Exception:
        latest_fcf = 0.0

    # ── Section 7: DCF Valuation ──────────────────────────────────────────────
    # Core intrinsic value estimate — flows directly from WACC in Section 6
    dcf_price = section_7_dcf(
        latest_fcf           = latest_fcf,
        shares_outstanding   = shares_outstanding,
        wacc                 = wacc_for_dcf,
        growth_rate          = 0.06,   # ← near-term FCF growth assumption
        terminal_growth_rate = 0.03,   # ← long-run perpetuity growth
        projection_years     = 5,
    )

    # ── Section 8: DCF Sensitivity ────────────────────────────────────────────
    # Tests robustness of Section 7 result across WACC & terminal growth combos
    section_8_dcf_sensitivity(
        latest_fcf         = latest_fcf,
        shares_outstanding = shares_outstanding,
        base_wacc          = wacc_for_dcf,
        base_tgr           = 0.03,
        growth_rate        = 0.06,
        projection_years   = 5,
        current_price      = current_price,
    )

    # ── Section 9: Book Value & Peer Multiples ────────────────────────────────
    # Market-based cross-check on Sections 7–8 intrinsic estimates
    bvps, avg_implied_price = section_9_market_valuation(
        ticker             = ticker,
        total_assets       = total_assets,
        total_liab         = total_liab,
        shares_outstanding = shares_outstanding,
        current_price      = current_price,
        net_income         = net_income,
        ebitda             = ebitda,
        peer_pe            = 28.0,   # ← replace with sector P/E average
        peer_ps            = 7.0,    # ← replace with sector P/S average
        peer_ev_ebitda     = 20.0,   # ← replace with sector EV/EBITDA average
        peer_pfcf          = 30.0,   # ← replace with sector P/FCF average
        peer_pb            = 10.0,   # ← replace with sector P/B average
    )

    # ── Section 10: Break-Even & Revenue Forecast ─────────────────────────────
    # Operational context — bridges accounting analysis to forward projections
    section_10_operational_analysis(
        ticker              = ticker,
        projection_years    = 3,
        revenue_growth_rate = 0.06,  # ← adjust to your forward revenue assumption
    )

    # ── Section 11: Valuation Summary & Scorecard ─────────────────────────────
    # Consolidates all three valuation methods into one closing table
    section_11_valuation_summary(
        current_price     = current_price,
        dcf_price         = dcf_price,
        bvps              = bvps,
        avg_implied_price = avg_implied_price,
    )


# ─────────────────────────────────────────────────────────────────────────────
# ENTRY POINT
# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    while True:
        ticker_input = input("\nEnter stock ticker symbol (or 'q' to quit): ").strip()
        if ticker_input.lower() in ("q", "quit", "exit"):
            print("Goodbye!")
            break
        if ticker_input:
            run_analysis(ticker_input)
