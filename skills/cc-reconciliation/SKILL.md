---
name: cc-reconciliation
description: >-
  Reconcile monthly password-protected credit card PDF statements against an
  Excel expense tracker workbook. Use when the user asks to reconcile credit
  card statements, check if a bank is charging anything extra, find missing or
  misattributed expense entries, or determine statement-end marker rows.
---

# Credit Card Statement Reconciliation

Reconcile monthly credit card PDF statements against the user's expense tracker
workbook, verify the final payable amount, flag discrepancies or misattributed
entries, and report the exact row to place each `<card> statement end` marker.

## How to Use

1. **Prerequisites (one-time):**
   - Python 3.10+ with PyMuPDF installed (`python -m pip install pymupdf`).
   - Install the skill globally by running `.\install.ps1` from the repo root.
2. **Monthly setup:**
   - Download your password-protected credit card statement PDFs into `~/Downloads/statements`.
   - Keep your expense tracker at `~/Downloads/reconciliation/expense_sheet.xlsx`.
3. **Run in Antigravity:**
   - Prompt the agent with something like:
     - *"Reconcile my credit card statements for this month"*
     - *"Check the new statement I dropped in Downloads/statements against my expense sheet"*
   - Provide each PDF's password when prompted (passwords are never saved).
   - After each statement is checked, add the reported `<card> statement end` marker to column `G` in your sheet so next month's run starts cleanly from that row.

## Default Locations

- **Statements folder:** `~/Downloads/statements`
- **Expense workbook:** `~/Downloads/reconciliation/expense_sheet.xlsx`
  - Monthly tabs named `JANUARY` .. `DECEMBER`
  - Columns: `A` Date (`DD/MM/YYYY`), `B` Expense, `C` Amount, `D` Mode of Payment (`CC`, `UPI`, `CASH`, etc.), `E` BY (card identifier, e.g. `IDFC`, `HDFCUPI`, `AXISNEO`, `SBI`), `F` Category, `G` Statement end markers (e.g. `sbi statement end`).

If either path is missing or the user provides a different path, use the user-provided path.

## Security Rules

- **Always ask the user for PDF passwords.** Never guess, brute-force, or persist passwords to disk.
- Do not save decrypted copies of statements unless the user explicitly asks.

## Procedure

### 1. Discover New Statements

Run the helper script [extract_pdf.py](./scripts/extract_pdf.py) to list PDFs in the statements folder and check which ones are encrypted:

```powershell
python <skill_dir>/scripts/extract_pdf.py --list "$env:USERPROFILE\Downloads\statements"
```

If `pymupdf` is not installed, install it first (`python -m pip install pymupdf`).

### 2. Unlock and Extract Statement Text

For each statement to reconcile:
1. If encrypted, ask the user for its password.
2. Extract the text using [extract_pdf.py](./scripts/extract_pdf.py):
   ```powershell
   python <skill_dir>/scripts/extract_pdf.py "<pdf_path>" --password "<pwd>"
   ```
   For long statements (>3 pages), pass `--out "<temp_txt_path>"` in a scratch directory and read it completely so no transactions are truncated.

### 3. Read Relevant Expense Sheet Tabs

Read the monthly sheet(s) covering the statement's billing period (typically the current month and previous month tabs):
- Locate the previous `<card> statement end` marker in column `G` (if present) and collect all rows for that card **after** that marker.
- Also keep all other rows in that date window in memory for misattribution checks.

### 4. Reconcile Transactions & Verify Final Amount

Perform all five checks for every statement:

1. **Transaction-by-transaction matching:**
   - Match each statement debit (including add-on card sections) to a sheet row under the card's `BY` column by **exact amount** and **date window (±2 days)** to account for posting delays.
   - Account for same-day duplicate charges paired with a credit/reversal (reconcile the net debit).
2. **Misattribution check:**
   - If a statement transaction is not found under the expected card's `BY` tag, scan **all other rows** in the sheet around that date and amount (other `CC` cards, `UPI`, `CASH`) and flag any likely misattributed entry.
3. **Missing / unbilled entries:**
   - Flag any statement debit not present anywhere in the sheet (needs manual intervention: forgotten expense or unauthorized charge).
   - Flag any sheet entry for that card within the billing period that is absent from the statement; if its date is on or right before the statement generation date, note it as likely **unbilled** (rolling into next month's statement).
4. **Final payable amount verification:**
   - Explicitly verify the full balance equation:
     `(Previous Balance − Payments & Credits) + Net Purchases + EMIs + Fees/Interest/GST − Cashback/Credits == Statement Total Amount Due`
   - Verify `Net Purchases == Sum of matched sheet rows`.
   - Flag any unexplained difference, late payment fee, finance charge, over-limit fee, annual fee, or unexpected GST.
   - Note any active EMI installments (principal + interest + GST) that are billed on the statement but tracked outside the monthly expense rows.
5. **Statement End Marker:**
   - Report the **last transaction row included in the statement** (tab name, row number, date, description, amount, and column `G` cell) so the user can place `<card> statement end` there. Marking the last posted transaction (rather than the cycle closing date) cleanly handles posting delays.

### 5. Output Format

For each statement, provide:
- **Reconciliation Status:** All Clear or Discrepancies Found (`X / Y` matched)
- **Final Amount Check:** Full equation breakdown, sheet sum vs. statement due, and due date
- **Flagged Items (if any):** Missing entries, misattributed entries, extra charges/fees, or unbilled items rolling to next cycle
- **Transaction Match Table:** Statement date, description, amount, and matched sheet tab/row/description
- **Statement End Marker:** Exact tab, row, cell (`G<row>`), date, and expense name

After all statements in the session are reconciled, provide a consolidated summary table across all cards with total payable amount, due dates, discrepancies, and marker rows.
