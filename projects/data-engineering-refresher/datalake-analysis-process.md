# Six Steps of Data Analysis: Study Guide (Datalake Project)

Oct 18, 2026 · @malik

The data analysis process has six steps (per [GeeksforGeeks](https://www.geeksforgeeks.org/data-analysis/six-steps-of-data-analysis-process/)): define the problem, collect data, clean data, analyze it, visualize the results, and interpret them into decisions. The Datalake project walked through all six, so each step below pairs the textbook idea with what you did at MCM.

## At a glance


| #   | Step                         | Textbook idea                                                                      | Datalake project                                                                                                                             |
| --- | ---------------------------- | ---------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------- |
| 1   | Define the Problem           | Know the question, stakeholders and success criteria before touching data          | Identified stakeholders (MCM employees), how they'd use the lake, which led to PII rules and field classification                            |
| 2   | Data Collection              | Pull relevant, complete data from multiple sources and document where it came from | Fivetran native connectors for Salesforce, NetSuite, Rippling, HubSpot; custom Connector SDK connector for Vanta; field and row-count audits |
| 3   | Data Cleaning                | Fix missing values, standardize, drop irrelevant columns                           | dbt `raw` → `staging` → `curated`, SCD-2 history, dedup of the classification seed, relationship tests, HMAC hashing of PII                  |
| 4   | Analyze the Data             | Statistics, correlations, trends, models, compared to hypotheses                   | Claude agent over MCP: certified metric SQL, exploratory SQL, Python change-decomposition tools                                              |
| 5   | Visualize the Results        | Simple, actionable charts and dashboards                                           | Claude-generated visuals through the same masked path; saved visuals stored as query specs                                                   |
| 6   | Interpret and Make Decisions | Turn findings into recommendations, communicate, monitor and iterate               | Promoting repeated questions to certified metrics, management sign-off on classifications, open decisions, audit log                         |


How to use this guide: for each step, read the idea, then the Datalake section, then try to explain the "in one sentence" line from memory before checking.

## Step 1: Define the Problem

Defining the problem means understanding what you are solving before any analysis starts, so the work answers the real question. Per the article, this covers identifying the core problem or opportunity, setting objectives and expected outcomes, understanding context, stakeholder needs and constraints, and defining success criteria.

**Key ideas to know**

- Start from the stakeholder's need, not from the data you happen to have.
- Objectives and success criteria turn a vague wish into something you can check later.
- Constraints (budget, compliance, team size) shape every later step.

**What this looked like in the Datalake project**

- **Who are the stakeholders?** MCM's own organization and employees: Sales, Finance, HR and management asking questions that cut across disconnected systems (Salesforce, NetSuite, Rippling, Vanta, HubSpot).
- **How will they use it?** Ask plain-English cross-system questions to a Claude agent and get charts, with no separate BI tool. That use case is what justified a warehouse plus an agent, not a one-off report.
- **What did that force us to decide?** Because an LLM sits between employees and the data, we had to keep PII away from the model and control who sees which field. That produced the two-axis classification: Axis A (who can see it: PUBLICINTERNAL, MANAGER, EXECUTIVE, RESTRICTED) and Axis B (what the LLM may receive: LLMOK, LLMMASKED, LLMBLOCKED).
- **What was out of scope, and why?** The internal platform (law-enforcement asset data) was removed from scope. It was the only reason for CJIS-style hosting, so dropping it also dropped the FedRAMP-style overhead and cost.
- **Constraints:** a 2-engineer team, a realistic timeline (about 10–13 weeks), and a steady-state budget (roughly $290–595/month including the Claude API in the Rev. 2 plan).
- **Sizing questions answered up front:** measured volume (about 130K Salesforce rows, roughly 72K changes a month) showed a single Postgres warehouse was enough. Object storage plus Spark or Snowflake would have solved a scale problem MCM does not have.
- **Business definitions as requirements:** questions like "what is last quarter?" need a decision from the business (fiscal year start, quarter boundaries) before anyone builds it. Open items such as a SALESREP visibility tier were deliberately left for management sign-off.

**In one sentence:** Defining the problem meant naming the stakeholders (MCM employees), how they would use the lake, and the risks that implied (PII reaching an LLM), which became the classification system and the scope boundary.

**Exam-style angle:** if asked "why does this step matter?", point to a decision it prevented, such as skipping an access-control rewrite later or avoiding a heavyweight platform you do not need.

## Step 2: Data Collection

Data collection is gathering data from the sources that can answer the defined problem. The article stresses that data should be relevant, accurate and complete, drawn from multiple sources, with each dataset's origin and structure documented, and with frequency, format and update needs considered. Typical sources are internal databases, APIs, surveys, web scraping and public datasets.

**Key ideas to know**

- Collect only what the problem needs; more data is not automatically better.
- Document the source, structure and refresh rate of every dataset.
- Multiple sources enrich the analysis but add joining and consistency work later.

**What this looked like in the Datalake project**

- **Sources:** Salesforce (CRM), NetSuite (financials), Rippling (HR), Vanta (compliance), and later HubSpot, all landed in Postgres.
- **Tooling choice:** Fivetran native connectors for Salesforce, NetSuite, Rippling and HubSpot, and a custom Fivetran Connector SDK (Python) connector for Vanta, because no vendor-built Vanta connector existed on any platform you evaluated. The earlier Airbyte path was replaced after a Salesforce OAuth problem and a stronger Fivetran demo and dbt integration.
- **Know your data before you pull it:** you ran a Salesforce field audit (104 objects, 3,006 fields) and a row-count audit. Only about 20 of roughly 54 shortlisted objects actually held data (about 130K rows total), so you ingested those and skipped the empty ones.
- **Least-privilege access:** you wrote up a dedicated read-only Salesforce API user limited to those 20 objects, rather than asking for broad access.
- **Documented origin and structure:** audit CSVs and spreadsheets recorded every field, with an "ingest" decision per field. The same audit approach was repeated for Rippling (630 fields, 174 marked to ingest) and started for HubSpot through its schema and properties endpoints.
- **API versus MCP:** for Rippling you reasoned that its MCP is built for live one-off questions, cannot feed a warehouse (Fivetran has no MCP source), and risks rate limits, so the REST API sync was the right collection path. The MCP became a separate self-service HR Q&A feature.
- **Frequency and cost:** sync cadence stayed an open tuning item, and Fivetran's free tier (500K pooled monthly active rows) made volume tracking a real constraint.
- **Verifying what landed:** comparing the Rippling audit to the landed schema found 92 of 174 planned fields missing (the worker table had only its id). That is why collection is not finished until you check completeness against the plan.
- **Source changes over time:** you studied what Fivetran does when a column is deselected or removed in the source (NULLs going forward, history kept, data lost only on a re-sync or an explicit drop), and wrote drift checks for it.

**In one sentence:** Collection meant choosing the right connector per system, auditing what each system actually holds, pulling only what was needed with least-privilege access, and verifying what landed against the plan.

**Exam-style angle:** link "document the data's origin and structure" to your field-audit spreadsheets, and link "data must be complete" to the Rippling landing discrepancy check.

## Step 3: Data Cleaning

Data cleaning prepares raw data for analysis, because raw data is rarely ready to use. The article lists four activities: impute or remove missing values deliberately, standardize, normalize or transform variables, remove irrelevant, redundant or inconsistent columns, and make sure data types and formats suit the analysis. Its example uses pandas to fill missing ages with the median and encode categories as numbers.

**Key ideas to know**

- Handle missing values on purpose (impute, drop or flag) instead of by default.
- Consistent types and formats are what make joins and aggregates trustworthy.
- Cleaned data is more reliable, but you must be able to prove it, which means tests.

**What this looked like in the Datalake project**

- **Layered transforms with dbt:** `raw` (exactly what Fivetran landed) → `staging` (views that rename and type-fix, nothing stored) → `curated` (tables you trust). Keeping raw untouched means you can always rebuild.
- **Standardizing types and formats:** you hit and fixed issues like postal codes landing with the wrong type and non-standard state codes, and made curated tables consistent across systems.
- **Keeping history correctly (SCD-2):** the five hub entities (Account, Contact, Lead, Opportunity, User) keep every version of a row using a surrogate key, a row hash to detect real changes, `valid_from`, `valid_to` and `is_current`. That is cleaning for time: "what did this account look like in March?"
- **Removing duplicates and irrelevant data:** you deduplicated the classification seed (3,073 → 3,069 fields) and verified it with a reconcile gate that fails if any landed column is unclassified. Empty Salesforce objects were never ingested.
- **Testing data quality:** `dbt build` runs about 150 checks. About 50 are `relationships` tests (referential integrity checks, since Postgres has no real foreign keys here). They caught two contacts pointing at an account that did not exist, an example of dirty source data you document rather than silently hide.
- **Deciding what a failure means:** the proposed test tiers separate "health" failures (privacy, masking, classification) that block publishing from "hygiene" warnings (like orphans) that alert after a threshold. You also argued an unclassified column should fail closed.
- **Cleaning for privacy:** sensitive values are hashed with HMAC when curated tables are built, so the plaintext does not exist for anyone with a raw SQL connection. API-level masking still decides who sees which field at request time. Two Postgres roles keep raw access separate from masked access.

**In one sentence:** Cleaning meant turning Fivetran's raw tables into typed, deduplicated, history-aware, tested and privacy-safe curated tables with dbt.

**Exam-style angle:** the textbook says "handle missing values deliberately." Your version is "decide what each failing test means (block, warn, or fix upstream) and write it down."

## Step 4: Analyze the Data

Analysis is the core step where patterns, trends and relationships are found. The article's activities are computing basic statistics (mean, median, mode, variance), finding correlations, trends and anomalies, applying models such as regression, clustering or classification, and comparing the findings to expectations or hypotheses. The method should follow the objective.

**Key ideas to know**

- Descriptive statistics summarize; correlation and models explain or predict.
- Always compare results against a hypothesis instead of accepting them at face value.
- Pick the technique from the question, not the other way around.

**What this looked like in the Datalake project**

- **Who does the analysis:** a Claude agent built on the Claude Agent SDK that picks MCP tools (one per source system) and combines results for cross-system questions like Salesforce pipeline versus NetSuite revenue.
- **Reviewed SQL for common questions:** your design notes call for about twenty board-level metrics (ARR, pipeline coverage, win rate, headcount) written as reviewed SQL that the agent selects and parameterizes. Anything else is answered but visibly labeled "Exploratory", which is your guard against comparing results to nothing.
- **Agreeing on definitions first:** a metric like win rate can be count-based or value-based, and measured from close date or created date. Analysis is only as good as the agreed definition, so definitions live in a registry with caveats.
- **Real computation instead of eyeballing:** to answer "why did this number change?", the design uses Python tools on cached query results: period comparison, change decomposition by region, product or rep, and significance tests, so the model explains a ranked result rather than guessing.
- **Avoiding traps in the data:** a fiscal-calendar table resolves "last quarter" to exact dates, and time-series tools exclude synthetic snapshot rows so trends are not distorted.
- **Speed and cost:** pre-aggregated KPIs (computed on a schedule, stored in a summary table) answer repeated executive questions quickly, at the price of being as fresh as the last job.
- **Joins across systems:** because everything sits in one warehouse, Salesforce and NetSuite can be joined, which is the reason the lake exists. You planned tests for those joins.
- **Analysis must respect access:** the same tool call that fetches data also runs the masking pass, so analysis never bypasses the classification from Step 1.
- "When analyzing the data, we wrote SQL queries that would would eventually turn into specific MCP tools that answer board-level metrics like ARR, win rate, headcount.. to see if our data will fit our objective)

**In one sentence:** Analysis meant letting an agent answer questions from certified, tested definitions, using exact computation for "why" questions and labeling anything unverified as exploratory.

**Exam-style angle:** "compare findings against hypotheses" maps to golden-set questions with hand-verified answers, which act as your known-good expectations.

## Step 5: Visualize the Results

Visualization turns complex data into charts, graphs and dashboards that people can understand quickly. The article's guidance is to choose suitable visuals (histograms, scatter plots, bar charts, heatmaps), highlight key trends, patterns and anomalies, keep visuals simple, intuitive and actionable, and combine charts into dashboards.

**Key ideas to know**

- Match the chart to the question: distribution, relationship, comparison or composition.
- Simple beats clever; a chart should make one point at a glance.
- Dashboards bundle visuals so stakeholders see the story in one place.

**What this looked like in the Datalake project**

- **No separate BI tool:** the plan dropped Metabase and Power BI. Claude generates visuals on request through the same MCP path as chat, which keeps one place to enforce access rules.
- **Saved visuals are recipes, not pictures:** a saved visual stores a query spec (which tool, which parameters, which chart type) and re-runs with the viewer's own role each time. So a manager and a sales rep opening the same saved chart each see only what their role allows, and the data is always fresh.
- **Shared org-wide projects:** a visual can be saved to a shared project so teams reuse good charts instead of re-asking.
- **Showing how reliable an answer is:** exploratory answers carry a visible "Exploratory" label with a "View SQL" option, so viewers know the number is not a certified metric.
- **Audience-aware presentation:** answers are shaped by user proficiency (guided, standard, analyst). Guided users get plain-language definitions; analysts can see the SQL and alternate definitions. Free-form SQL is simply not offered to the guided band.
- **Front-end choices:** your notes cover React tables, caching and streaming for artifact output, and load testing, since visuals are generated on demand.
- **Masking applies to visuals too:** a chart is just another tool result, so classification from Step 1 still controls which fields can appear.

**In one sentence:** Visualization meant letting Claude draw charts on demand and saving them as role-aware query specs so every viewer gets a fresh, correctly masked picture.

**Exam-style angle:** the article says visuals should be "simple and actionable." Your twist is that they must also be safe, meaning re-evaluated per viewer rather than cached as images.

## Step 6: Interpret and Make Decisions

The last step turns results into actionable insight and data-driven decisions. The article's activities are explaining results in the context of the original problem, giving actionable recommendations, communicating clearly to stakeholders, and monitoring outcomes so you can iterate. (Its worked example trains a model and reports accuracy; the point is that numbers only matter once they are tied back to the question.)

**Key ideas to know**

- Interpret against the original problem from Step 1, not in isolation.
- Recommendations must be actionable and communicated in the stakeholder's language.
- Monitor outcomes and loop back; the process is iterative, not linear.

**What this looked like in the Datalake project**

- **Closing the loop with Step 1:** the classification spreadsheet was summarized for managers with a plaintext example for each field, so they could decide things like whether a customer address should be LLMOK for sales use. That is interpretation plus communication to non-technical stakeholders.
- **Decisions recorded, not assumed:** the plan tracks open decisions with owners (Azure versus GCP for production Postgres, Fivetran final pricing, Rippling pricing, the SALESREP tier, HubSpot overlap with Salesforce).
- **Explaining results to the right audience:** the agent states the agreed definition in plain language for guided users and surfaces alternate definitions for analysts.
- **Learning from usage:** repeated exploratory questions are logged and, by your design, promoted into certified metrics after review and sign-off.
- **Monitoring and iterating:** sync cadence tuning, schema drift checks, a daily health check, MAR (billing) watching and the audit log of every access let you see whether the system still serves the original need.
- **Plans change with evidence:** the plan moved from Airbyte to Fabric to Fivetran, and added HubSpot, each time re-deciding from the facts. Writing those pivots down is the "communicate findings" habit in practice.

**In one sentence:** Interpretation meant turning findings into decisions managers could make, recording what is still undecided, and feeding usage and monitoring back into the next iteration.

**Exam-style angle:** a common prompt is "why is the process cyclical?" Use the promotion of exploratory questions to certified metrics, or the plan pivots, as your example.

## Self-quiz

Answer out loud, then check the step section above.

1. Who were the stakeholders in the Datalake project, and which two design decisions came directly from how they would use it?
2. Why did you audit Salesforce fields and row counts before ingesting anything?
3. What does the staging layer hold (views or tables), and why does raw stay untouched?
4. What problem does SCD-2 solve, and which five entities got it?
5. Why hash PII in the database if the API already masks it?
6. What is the difference between a certified metric and an exploratory answer?
7. Why are saved visuals stored as query specs instead of images?
8. Name one decision still open and who needs to make it.
9. Why is the six-step process cyclical? Give a Datalake example.



## Key terms


| Term               | Meaning in this project                                                                          |
| ------------------ | ------------------------------------------------------------------------------------------------ |
| Axis A             | Who can see a field (PUBLICINTERNAL, MANAGER, EXECUTIVE, RESTRICTED)                             |
| Axis B             | Whether a field may reach the LLM (LLMOK, LLMMASKED, LLMBLOCKED)                                 |
| Masking pass       | The single enforcement point: every MCP tool checks the caller's role before returning data      |
| Fivetran           | Managed ingestion tool; native connectors plus a custom SDK connector for Vanta                  |
| dbt layers         | raw (landed) → staging (views) → curated (trusted tables), plus a meta schema for classification |
| SCD-2              | Keep every version of a row with validfrom, validto and iscurrent                                |
| Certified metric   | A reviewed, parameterized SQL definition the agent can run with a known meaning                  |
| Exploratory answer | A composed-on-demand result, visibly labeled as not certified                                    |
| Query spec         | Saved visual = tool, parameters and chart type, re-run per viewer                                |
| MAR                | Monthly active rows, Fivetran's billing unit (free up to 500K pooled)                            |




## Sources

- [Six Steps of Data Analysis Process, GeeksforGeeks](https://www.geeksforgeeks.org/data-analysis/six-steps-of-data-analysis-process/) for the six steps and their definitions.
- Your Obsidian notes (Learned, Plans, KPIs, Question to Certified Metric, SCD-2, Hashing DB PII, Rippling Audit, HubSpot discovery, and others) and the project's CLAUDE.md for the Datalake details.

