# Cakafeel Tally Tools

A small TDL (Tally Definition Language) add-on for **TallyPrime** that adds a
`Cakafeel Tools` menu to the Gateway of Tally with three reports that Tally
does not give you out of the box in this shape.

| Report | What it answers |
|---|---|
| **Receivables Ageing** | Which customer bills are open, how old each one is, and how much money sits in the 0–30 / 31–60 / 61–90 / 90+ day buckets. |
| **Payables Ageing** | The same, for supplier bills. |
| **Party Master Health Check** | Which debtor/creditor masters are missing a GSTIN, state, PAN, or any contact detail — i.e. the ones that will bite you at filing or payment time. |

All three are period-aware (`F2` changes the period on the ageing reports) and
carry the standard Print and Export buttons, so they go straight to
PDF/Excel/CSV.

## Layout

```
src/
  cakafeel-tools.tdl   main loader — menu hook + shared configuration
  ageing.tdl           receivables / payables ageing
  party-health.tdl     party master completeness check
```

`cakafeel-tools.tdl` `#Include`s the other two, so it is the only file you
need to load.

## Installing

1. Copy the `src` folder somewhere stable, e.g. `C:\TallyAddons\cakafeel\`.
2. In TallyPrime: `F1 (Help)` → `TDL & Add-On` → `F4: Manage Local TDLs`.
3. Set **Loading of TDLs on startup** to `Yes`.
4. Add the full path to `cakafeel-tools.tdl` and accept.
5. Restart TallyPrime. `Cakafeel Tools` appears on the Gateway of Tally.

On Tally.ERP 9 the equivalent is `F12: Configure` → `Product & Features` →
`F4: Manage Local TDL`, or a `User TDL = Yes` / `TDL = <path>` pair in
`tally.ini`.

For deployment to other machines, compile to a `.tcp` first
(`Ctrl+Alt+T` → `F4` → compile) and distribute that instead of the source.

## Configuration

Everything you would normally want to change lives in one block at the bottom
of `src/cakafeel-tools.tdl`:

```
[System: Formula]
    CFLDebtorGroup   : "Sundry Debtors"
    CFLCreditorGroup : "Sundry Creditors"
    CFLLim1 : 30
    CFLLim2 : 60
    CFLLim3 : 90
```

- `CFLDebtorGroup` / `CFLCreditorGroup` — the reserved group names the ageing
  and health reports treat as "parties". Change these if your chart of
  accounts is renamed or non-English.
- `CFLLim1..3` — the upper bound in days of the first three ageing buckets.
  The fourth bucket is everything older than `CFLLim3`. The column headings
  are generated from these values, so changing them relabels the report too.

## How the ageing works

Bills come from a `Type: Bills` collection, filtered down to bills with a
non-zero closing balance whose party sits under the debtor (or creditor)
group. Age is `##SVToDate - $BillDate`, so a bill is aged from its **bill
date**, not from its due date. If you would rather age against the credit
period, `$BillCreditPeriod` is already fetched in `CFLBillColl` — change
`CFLAgeDays` in `src/ageing.tdl` to subtract it.

Amounts keep Tally's natural sign, so they display with the correct `Dr`/`Cr`
suffix and the bucket columns total up per side without any sign juggling.

## Verification status

The TDL here is written against documented TallyPrime syntax and its internal
references have been cross-checked (every `Part`/`Line`/`Field`/`Collection`
and `@@formula` referenced is defined), but **it has not been compiled or run
against a real Tally company** — there is no Tally binary in the environment
it was written in. Load it on a test company first.

Two spots are the most likely to need a nudge on a first load:

- The reserved group names in `CFLDebtorGroup` / `CFLCreditorGroup` must match
  your company exactly.
- The party master methods (`$PartyGSTIN`, `$GSTRegistrationType`,
  `$LedStateName`, `$IncomeTaxNumber`) are TallyPrime GST-era names; on older
  Tally.ERP 9 releases without GST they will not resolve and those columns
  need removing from `src/party-health.tdl`.

## Possible next additions

- Drill-down from a health-check row straight into ledger alteration.
- Party-wise (rather than bill-wise) ageing summary with explode-to-bills.
- Overdue-by-credit-period listing, as a filter on the existing collection.
