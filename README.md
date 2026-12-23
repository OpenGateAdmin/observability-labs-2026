# Observability labs, 2026

Small, reproducible labs behind Stephen Ternes's videos and carousels on observability and AI operations: the OpenTelemetry Collector, Prometheus alerts and PromQL, tracing, and AI agents. Each folder is one lab you can run on a laptop with Docker (and, for the AI labs, Ollama).

Every service, alert, customer and "secret" in these labs is made up.

## Honesty note

The results below are from one run on a laptop in December 2026. They show what happened once, on one machine, with simulated or synthetic traffic. Timings and counts will differ on yours. Try them with your own traffic and your own configs before you trust a number. Where a step or a command was not saved from the original run, the lab README says so.

## Labs

| Folder | What it shows | Matching video / carousel | How to run | Tool versions (as recorded) |
|---|---|---|---|---|
| [01-collector-no-data](01-collector-no-data) | Six checks when the Collector runs but no data arrives: config, listen address, port vs protocol, unused receiver, debug exporter, accepted vs sent | Carousel: "The Collector is running. Where's your data?"; Shorts: "Connection refused" on port 4317, 4317 or 4318?, Your receiver is set up and still off, See exactly what your Collector receives, Check a Collector config before you deploy it | `bash run.sh` | Collector contrib 0.159.0 |
| [02-collector-memory](02-collector-memory) | 200 MB Collector, dead backend, 60 x 3,000 spans: no limiter vs `memory_limiter` at 1s vs 100ms | Carousel: "Your OpenTelemetry Collector keeps dying"; Short: Collector keeps restarting? Check memory first | `bash run.sh` | Collector contrib 0.159.0 |
| [03-collector-pipeline-recipes](03-collector-pipeline-recipes) | Filter health checks, rename with OTTL, redact emails, exporter batching, a full sending queue | Shorts: Drop health-check spans before you pay for them, Rename an attribute without touching the app, Strip personal data before it leaves your network, The batch processor is changing, The Collector drops data during your outage | `bash run.sh` | Collector contrib 0.159.0 |
| [04-promql-gotchas](04-promql-gotchas) | rate vs irate vs increase, `histogram_quantile` without `le`, label mismatch in division, low-traffic alerts, top metric | Carousels: "Same counter, two answers", "One metric was 36% of all the data", "5 ways a Prometheus alert fails without telling you"; Shorts: rate, irate or increase?, Your p99 is wrong if you dropped "le", Your error rate query returns nothing, One failure, 10% error rate, 3 AM page, Find the metric eating your storage, Who tells you when alerting is down? | `bash run.sh` | Prometheus 3.13.1 (promtool); OpenTelemetry Demo 3.1.0 for the top-metric step |
| [05-silent-alerts](05-silent-alerts) | `absent()` vs a rule that finds nothing; `for: 5m` vs `for: 1m` on a 2-minute outage | Carousel: "5 ways a Prometheus alert fails without telling you"; Shorts: The alert that can't fire when the service dies, A 2-minute outage your alert never saw | `bash run.sh` | Prometheus 3.13.1 (promtool) |
| [06-checked-snippets](06-checked-snippets) | The copy-paste blocks from the videos, each run through promtool, amtool or `otelcol validate` | Short: Test an alert before it has to work (promtool), plus the copy-paste blocks of labs 03 to 05 | `bash run.sh` | Prometheus 3.13.1, Collector contrib 0.159.0, Alertmanager (version not recorded) |
| [07-trace-context-and-logs](07-trace-context-and-logs) | A gateway that drops `traceparent` splits one trace into two; trace id on a log line | Shorts: Why your trace breaks in half, Jump from a log line to its trace; Observability 101 episode 3 (traces) | `bash run.sh` | OpenTelemetry Python SDK (version not recorded) |
| [08-trace-an-llm-call](08-trace-an-llm-call) | Tracing one local LLM call with GenAI attributes: the slow part was model load | Carousel: "Your AI feature is slow. Trace it."; Short: Trace one AI call from prompt to answer | `bash run.sh` | Ollama, llama3.2:3b |
| [09-grafana-datasource](09-grafana-datasource) | "No data" in Grafana from a `localhost` data source URL inside a container | Short: "No data": find the broken step in 60 seconds | `bash run.sh` | Grafana 13.1.0, Prometheus 3.13.1 |
| [10-is-it-done](10-is-it-done) | Two-site service that "installed fine": 6 of 6 green checks, 0 of 50 orders at site B, 0 alerts; then the fixes | Long video: "It Installed. Is It Done?" (February 2027) | `bash run.sh` | Prometheus 3.13.1, Alertmanager 0.27.0, Postgres 16, Redis 7, Python 3.12 |
| [11-ai-agent-permissions](11-ai-agent-permissions) | An AI agent with a delete tool: a written rule vs a read-only permission; the whole request in one trace | January 2027 AI videos (the agent that deleted an alert; one rule, 16 of 20 tries; tracing the agent; MCP demo); related carousel: "What I'd never let an AI agent do in production" | `bash run.sh` | Python 3.12.13, mcp 2.4.0, ollama 0.6.5, opentelemetry-sdk 1.46.2; llama3.2:3b, mistral:7b-instruct |
| [12-alert-routing-small-models](12-alert-routing-small-models) | Small local models sorting 40 alerts to 4 teams, short prompt vs clearer prompt | January 2027 AI videos | `bash run.sh` | Python 3.12.13, ollama 0.6.5; llama3.2:3b, mistral:7b-instruct |
| [13-ai-key-audit](13-ai-key-audit) | Which AI tool connections on a computer hold keys in plain text (prints names, never values) | January 2027 AI video: "Who holds the keys to your AI?" | `bash run.sh` | Python 3 (standard library only) |
| [14-ai-on-call](14-ai-on-call) | 126 AI incident briefs: clean vs noisy alerts vs data that can't prove the cause; cause and owner scored by script | Long video: "Where AI Actually Helps On Call" (February 2027) | `bash run.sh` | Claude Code CLI; Claude Haiku 5.5, Claude Opus 5.5; Python 3.13 |
| [15-agent-said-done](15-agent-said-done) | A mouse-and-keyboard agent opens a helpdesk ticket 72 times: plain tools ("ok when sent") vs read-back checks; 15 false successes vs 0, every step traced | Long video: "Your AI Agent Says 'Done.' It Did Nothing." (December 26, 2026) | `bash run.sh` | Claude Code CLI; Claude Haiku 5.5, Claude Opus 5.5; Playwright 1.66.1, Flask 3.1.3, OpenTelemetry SDK 1.46.2, Jaeger 2.5.0 |
| [16-fake-release-check](16-fake-release-check) | 4 checks and a script that flags a look-alike GitHub release (the fake Freefall repo: 4 red flags; the real one: looks real) | Long video: "The Fake Freefall Repo: Spot a Malware Clone in 2 Minutes" (December 27, 2026) | `python check_release.py OWNER/REPO` | Python 3 (standard library only) |

Each lab folder has its own README with the steps and the result recorded at the time.

## Requirements

- Docker (labs 01 to 10).
- Bash. On Windows, Git Bash works; the scripts were first run there.
- Python 3.12 and [Ollama](https://ollama.com) for labs 08, 11 and 12.

## License

Code and configuration are under the MIT License. Text and data (READMEs, results, logs, sample data) are under CC BY 4.0, attribution "Stephen Ternes, AspectIQ". See [LICENSE](LICENSE).
