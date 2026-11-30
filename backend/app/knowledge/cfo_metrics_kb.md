# CFO metric knowledge
Version: 1.0.0. Reviewed: 30 November 2026. Scope: current Coastal Pulse prototype.

Definitions, formulas, targets and scenario assumptions are not live readings. An em dash in a dashboard reading is not zero. Never invent a current value from a target.

## cfo_metric_unit_cost | Blended AI cost per LC
Roles: CFO
Category: CFO metrics
Keywords: blended ai cost per lc metric dashboard explain definition formula target meaning rupee rupees 85 blended unit economics cap
Q: What does blended ai cost per lc mean?
A: Known recorded provider AI spend divided by all Centre 1 presentations, plus the configured gateway/archive side allocation, gives blended allocated cost per LC. The cap is INR 85 per LC. Diagnostic presentations are included in the denominator; this is not the cost of an exclusively live-AI run. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /exec/cfo | Open CFO workspace

## cfo_metric_side_allocation | Gateway archive side allocation
Roles: CFO
Category: CFO metrics
Keywords: gateway archive side allocation metric dashboard explain definition formula target meaning 
Q: What does gateway archive side allocation mean?
A: INR 12 per LC is the fixed gateway/archive allocation used in the cost scenario, not an observed infrastructure invoice. Keep this separate from provider token spend and from the INR 1.20 lakh monthly ROI run-cost assumption. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /exec/cfo | Open CFO workspace

## cfo_metric_fee_margin | Cost share of LC fee margin
Roles: CFO
Category: CFO metrics
Keywords: cost share of lc fee margin metric dashboard explain definition formula target meaning 
Q: What does cost share of lc fee margin mean?
A: Cost divided by the actual LC fee margin measures commercial affordability; the target is below 1 percent. The INR 85 cost cap alone does not establish this percentage without the fee-margin denominator. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /exec/cfo | Open CFO workspace

## cfo_metric_extractor_tokens | Extractor token breakdown
Roles: CFO
Category: CFO metrics
Keywords: extractor token breakdown metric dashboard explain definition formula target meaning input cached output thinking reasoning tokens token extractor extraction
Q: What does extractor token breakdown mean?
A: Extractor usage includes cited field extraction and document semantic comparison. Input tokens include cached input, so do not add cached tokens twice. Visible output is returned content; reasoning tokens are separately reported internal usage. Costs use configured per-model input, cache and output rates; reasoning uses the output rate. Rate-derived INR splits use FX 92.99 and are distinct from recorded spend. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /exec/cfo | Open CFO workspace

## cfo_metric_critic_tokens | Semantic Critic token breakdown
Roles: CFO
Category: CFO metrics
Keywords: semantic critic token breakdown metric dashboard explain definition formula target meaning input cached output thinking reasoning tokens token semantic critic
Q: What does semantic critic token breakdown mean?
A: The document semantic critic independently reviews proposed AI interpretations. Its input, cached input, visible output, reasoning tokens and cost show the expense of this quality-control stage. Portal Assistant grounding-critic calls belong to Assistant usage rather than this document-critic group. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /exec/cfo | Open CFO workspace

## cfo_metric_assistant_tokens | Assistant token breakdown
Roles: CFO
Category: CFO metrics
Keywords: assistant token breakdown metric dashboard explain definition formula target meaning input cached output thinking reasoning tokens token assistant
Q: What does assistant token breakdown mean?
A: Assistant usage includes question interpretation, answer generation and independent grounding critique. Separate its input, cached input, visible output and reasoning costs from document pre-check costs. Unknown provider usage is not zero spend. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /exec/cfo | Open CFO workspace

## cfo_metric_other_tokens | Other action tokens
Roles: CFO
Category: CFO metrics
Keywords: other action tokens metric dashboard explain definition formula target meaning 
Q: What does other action tokens mean?
A: Other actions capture model usage outside Extractor, Semantic Critic and Assistant, including prompt tuning. This keeps total usage attributable across the ledger without silently omitting actions. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /exec/cfo | Open CFO workspace

## cfo_metric_retry_burn | Retry correction token burn rate
Roles: CFO
Category: CFO metrics
Keywords: retry correction token burn rate metric dashboard explain definition formula target meaning 
Q: What does retry correction token burn rate mean?
A: Retry burn measures tokens or spend consumed by repeats and corrections relative to a defined total workload. Link attempts to the original logical request before calculating a retry rate. Failed-call spend alone is not the retry rate. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /exec/cfo | Open CFO workspace

## cfo_metric_cache_savings | Prompt cache savings estimate
Roles: CFO
Category: CFO metrics
Keywords: prompt cache savings estimate metric dashboard explain definition formula target meaning cache cached hit hits saving savings tokens
Q: What does prompt cache savings estimate mean?
A: Estimate cache savings as cached input tokens multiplied by the difference between normal-input and cached-input prices per million, converted at FX 92.99. Sum per model using its configured rates. This is an estimate, not provider-bill reconciliation or a measure of answer quality. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /exec/cfo | Open CFO workspace

## cfo_metric_provider_spend | Primary versus fallback recorded spend
Roles: CFO
Category: CFO metrics
Keywords: primary versus fallback recorded spend metric dashboard explain definition formula target meaning 
Q: What does primary versus fallback recorded spend mean?
A: Primary and fallback totals show recorded known-usage spend and call counts on each route. The configured comparison is gemini-3.5-flash-lite versus openai/gpt-oss-120b. Different workloads mean a higher total is not evidence of a higher price for the same request. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /exec/cfo | Open CFO workspace

## cfo_metric_fallback_delta | Comparable fallback cost delta
Roles: CFO
Category: CFO metrics
Keywords: comparable fallback cost delta metric dashboard explain definition formula target meaning 
Q: What does comparable fallback cost delta mean?
A: Compare the same workload and token categories on primary and fallback pricing to estimate incremental fallback cost. Matched requests are needed; subtracting aggregate spend from unequal workloads is misleading. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /exec/cfo | Open CFO workspace

## cfo_metric_unmetered | Unmetered usage unknown calls
Roles: CFO
Category: CFO metrics
Keywords: unmetered usage unknown calls metric dashboard explain definition formula target meaning 
Q: What does unmetered usage unknown calls mean?
A: These attempts returned no usable provider token accounting. Known cost totals exclude unknown usage; unknown does not mean free or zero. Conservative budget allowances can remain reserved pending billing reconciliation. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /exec/cfo | Open CFO workspace

## cfo_metric_timeouts | Timed out calls
Roles: CFO
Category: CFO metrics
Keywords: timed out calls metric dashboard explain definition formula target meaning 
Q: What does timed out calls mean?
A: A timeout means an attempt exceeded its response deadline. Count it separately from all failures and from retries. A later successful fallback does not erase the original timeout or establish its provider cost. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /exec/cfo | Open CFO workspace

## cfo_metric_checker_minutes | Measured checker minutes per bundle
Roles: CFO
Category: CFO metrics
Keywords: measured checker minutes per bundle metric dashboard explain definition formula target meaning 
Q: What does measured checker minutes per bundle mean?
A: Actual hands-on checker examination time differs from total turnaround. The scenario starts at 55 minutes: Base saves 18 minutes to reach 37; Half-Right saves 9 minutes to reach 46. A 9-minute saving is not a 9-minute total review. Scenario assumptions are not observed pilot speed. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /exec/cfo | Open CFO workspace

## cfo_metric_turnaround | Turnaround P50 P95
Roles: CFO
Category: CFO metrics
Keywords: turnaround p50 p95 metric dashboard explain definition formula target meaning p50 p95 median percentile percentiles working days latency
Q: What does turnaround p50 p95 mean?
A: P50 is median elapsed completion time: half of cases finish within it. P95 captures the slower tail: 95 percent finish within it. Targets are at most 1.0 and 1.5 working days respectively. Use submission and completion timestamps with a defined business calendar; active-review seconds alone cannot establish turnaround. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /exec/cfo | Open CFO workspace

## cfo_metric_scale | Three centre volume and loaded hourly cost
Roles: CFO
Category: CFO metrics
Keywords: three centre volume and loaded hourly cost metric dashboard explain definition formula target meaning 
Q: What does three centre volume and loaded hourly cost mean?
A: The business case models 1,444 portal LCs per month across three centres at INR 1,200 per checker hour. This is distinct from the current Centre 1 pilot case count and provider-spend telemetry. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /exec/cfo | Open CFO workspace

## cfo_metric_capacity | Annual CDCS hours redirected
Roles: CFO
Category: CFO metrics
Keywords: annual cdcs hours redirected metric dashboard explain definition formula target meaning 
Q: What does annual cdcs hours redirected mean?
A: Annual redirected hours equal 1,444 monthly LCs times saved minutes divided by 60 times 12. Base 18-minute savings yield 5,198.4 hours; Half-Right 9-minute savings yield 2,599.2 hours. Capacity supports complex cases and mentoring; it does not prove nine full-time replacements among 41 retiring checkers. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /exec/cfo | Open CFO workspace

## cfo_metric_monthly_net | Monthly net value
Roles: CFO
Category: CFO metrics
Keywords: monthly net value metric dashboard explain definition formula target meaning 
Q: What does monthly net value mean?
A: Monthly gross capacity value is 1,444 times saved minutes divided by 60 times INR 1,200. Subtract INR 120,000 monthly run cost: Base net is INR 399,840, approximately INR 4.00 lakh; Half-Right net is INR 139,920, approximately INR 1.40 lakh. Capacity value is not necessarily cash savings. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /exec/cfo | Open CFO workspace

## cfo_metric_payback | Build payback months
Roles: CFO
Category: CFO metrics
Keywords: build payback months metric dashboard explain definition formula target meaning 17.1 17.2 6.0 months break even rounded rounding exact headline
Q: What does build payback months mean?
A: Payback equals INR 2,400,000 build cost divided by monthly net value. Exact Base payback is about 6.0024 months. Exact Half-Right is about 17.1527 months, rounded to 17.2. The brief headline 17.1 uses rounded monthly net value. Keep headline and exact arithmetic distinct; the cumulative curve crosses zero at break-even. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /exec/cfo | Open CFO workspace

## cfo_metric_roi | Year one net ROI
Roles: CFO
Category: CFO metrics
Keywords: year one net roi metric dashboard explain definition formula target meaning roi return investment 100 -30 year annual cumulative
Q: What does year one net roi mean?
A: Year-1 net ROI equals twelve months of monthly net value minus the INR 24 lakh build investment, divided by that investment. Base is approximately positive 100 percent; Half-Right approximately negative 30 percent. The negative scenario has not recovered its build investment within year one. Do not add provider costs a second time to the fixed-run-cost ROI view. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /exec/cfo | Open CFO workspace

## cfo_metric_exporter_days | Exporter days saved retention proxy
Roles: CFO
Category: CFO metrics
Keywords: exporter days saved retention proxy metric dashboard explain definition formula target meaning 
Q: What does exporter days saved retention proxy mean?
A: 51,984 exporter-days saved annually is the brief's retention proxy at three-centre portal scale, supporting LC fee and FX balance retention against 18 percent attrition. It is excluded from net ROI and is not directly booked revenue. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /exec/cfo | Open CFO workspace

## cfo_metric_refusal_proxy | Issuing bank refusal exposure proxy
Roles: CFO
Category: CFO metrics
Keywords: issuing bank refusal exposure proxy metric dashboard explain definition formula target meaning 
Q: What does issuing bank refusal exposure proxy mean?
A: INR 6.4 crore is the brief's refusal-exposure defense proxy. It is not booked income, expected savings, measured avoided loss or a count of observed refusals. Keep it excluded from net ROI. A dash in a current reading is not zero; use verified dashboard values for current readings, and keep targets and scenarios distinct.
Next: /exec/cfo | Open CFO workspace
