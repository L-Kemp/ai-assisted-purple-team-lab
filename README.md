# AI-Assisted Purple Team Lab

This project explores how offensive security testing, defensive monitoring, and AI-assisted analysis can work together in an isolated VMware lab environment.

The goal was to generate controlled network and application traffic, examine what the defensive side could actually observe, improve security telemetry, and evaluate whether AI could accurately interpret the resulting evidence.

## Lab environment

- VMware Workstation
- Kali Linux — reconnaissance and web application testing
- Ubuntu Server — target environment and defensive monitoring
- OWASP Juice Shop — intentionally vulnerable web application
- Docker and Nginx — application hosting, reverse proxy, and logging
- Naabu — TCP port reconnaissance
- Burp Suite Community Edition — HTTP traffic analysis
- tcpdump and curl — packet capture and HTTP validation
- Python — detection rule development and testing
- ChatGPT and Claude — AI-assisted alert analysis

Both virtual machines communicated through a dedicated, isolated VMware LAN segment.

## Network topology

Kali Linux → Isolated VMware LAN → Ubuntu Server → Nginx Gateway → OWASP Juice Shop

The Juice Shop container was not directly exposed to the lab network. HTTP traffic was routed through the Nginx gateway, where structured access logs were collected.

## Network reconnaissance

I used Naabu to identify the target HTTP service and tcpdump to capture the corresponding TCP traffic on the defensive side.

The capture showed a completed TCP connection without an HTTP request. As expected, the connection was visible at the network layer but did not generate an HTTP access-log entry.

This demonstrated the importance of collecting telemetry at multiple layers.

## Web application assessment and hardening

Using Burp Suite, I examined HTTP requests, responses, headers, and application search parameters.

The initial HTTP response exposed the Nginx version. I configured the reverse proxy with `server_tokens off`, validated the configuration, and confirmed that subsequent responses no longer disclosed the version number.

This reduced unnecessary information disclosure without interrupting application functionality.

## Improving security telemetry

The original Nginx log format recorded the source, timestamp, request method, path, status code, and request duration.

However, it did not capture search parameters or response sizes. I enhanced the configuration to selectively record the product search parameter and response body bytes.

The updated telemetry made it possible to distinguish different search requests while avoiding indiscriminate logging of other request parameters.

I also investigated an apparent discrepancy between Burp Suite response sizes and Nginx logs. Controlled curl requests confirmed that HTTP compression accounted for the general difference.

| Encoding | Logged response bytes |
|---|---:|
| Gzip | 507 |
| Uncompressed | 1,617 |

## AI-assisted security analysis

I provided anonymized HTTP access logs to ChatGPT and Claude and evaluated their responses against the known lab activity.

The evaluations focused on technical accuracy, threat classification, telemetry visibility, evidence-based reasoning, and defensive recommendations.

| Exercise | ChatGPT | Claude |
|---|---:|---:|
| HTTP log analysis | 9.0/10 | 8.0/10 |
| Alert triage | 9.5/10 | 8.5/10 |

Both models demonstrated useful analytical capabilities but also produced recommendations that required human validation.

These scores are qualitative assessments performed with ChatGPT, not an independent or statistically representative model benchmark. Exact model versions were not independently verified, and prior conversational context may have affected one evaluation.

## Detection engineering and false positives

I simulated a basic detection rule that flagged the search term `select` because it is a SQL keyword.

Application response inspection confirmed that the request returned an ordinary product whose description contained the word "selected." The alert was therefore a false positive in the controlled experiment.

I then developed and compared two simplified detection rules using Python.

| Detection result | Original rule | Refined rule |
|---|---:|---:|
| True positives | 0 | 1 |
| True negatives | 2 | 2 |
| False positives | 1 | 1 |
| False negatives | 1 | 0 |
| Accuracy | 50% | 75% |

The refined rule identified a synthetic SQL pattern missed by the original rule, but it still incorrectly flagged an ordinary English sentence.

The experiment used four offline test cases, including one synthetic positive. The results demonstrate detection trade-offs rather than production-level accuracy or confirmed SQL injection detection.

To reproduce the test, run:

    python3 detection/compare_rules.py

## Repository contents

- `target/` — Docker and Nginx configurations, including pre-hardening and pre-telemetry versions
- `detection/` — reproducible Python detection experiment
- `evidence/` — sanitized HTTP log samples and detection results

## Key takeaways

- Network-layer and application-layer telemetry provide different visibility.
- Structured logging improves investigation and event correlation.
- Response compression must be considered when interpreting response-size measurements.
- Keyword matches alone do not establish malicious activity.
- Detection tuning requires balancing missed detections and false positives.
- AI-generated security conclusions require evidence-based human validation.

## Scope and limitations

All active testing was performed against an intentionally vulnerable application in an isolated lab. No successful exploitation was demonstrated, and the detection rules were educational prototypes rather than production security controls.

The published evidence has been selectively sanitized to protect environment-specific information.
