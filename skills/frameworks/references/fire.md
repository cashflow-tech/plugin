# FIRE (financial independence, retire early)

Two numbers drive it: **annual spending** and **savings rate**.

- **FI number** = annual spending ÷ the withdrawal rate the user picks. Cashflow sets no withdrawal rate. Ask which one they use. The common starting point is 4% (25× spending), from William Bengen's 1994 study and the Trinity study, and many FIRE writers use 3–3.5% for retirements longer than 30 years. Say which rate you used.
- **Annual spending:** `fi.annual_spend` from `query { "period": "trailing_12m", "include": ["fi"] }`. If `extrapolation_reliability` is `low`, say the year is extrapolated from a short window.
- **Savings rate:** `fi.savings_rate` (Cashflow's operating rate: income minus spending, over income, from bank feeds). FIRE writers often compute it on gross pay with retirement contributions added back. Say which definition you're quoting, and ask for payroll contributions if the user wants the gross version.
- **Invested assets:** `investments { "balance_sheet": {} }` when the `investments` tool is listed; otherwise ask the user.
- **Decumulation:** if `fi.decumulation` is true, the household is already living off investments. Frame it as a draw rate (spending ÷ invested assets), not a savings rate.

Cashflow's forecast projects cash, never markets. Don't project portfolio growth or a retirement date as a Cashflow figure. If the user asks how long FI will take, label the projection as the FIRE rule of thumb, with its assumed return, and not as a forecast.
