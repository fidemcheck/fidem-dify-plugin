# Fidem shop check

Check which company runs an online shop before your agent pays it. Free, and no API key needed.

For any shop domain, Fidem returns which company the website says it is and whether that company is in an official register (EU VIES, UK Companies House), the domain age, the first archived copy, the TLS certificate, the stated return window, whether the domain is on open phishing lists and whether its robots.txt lets AI agents in. Each fact comes with its source and date. When the shop has proved it controls the domain and represents its company, Fidem signs it and `decision` is `verified`.

Fidem gives no score and no buying advice, and says nothing about product quality or delivery.

## Setup

1. Install the plugin from the Dify Marketplace.
2. Open **Tools > Fidem shop check > Authorize**. The API key is optional: leave it empty and save to use the free lookup (50 lookups a day per connection). A free key from https://fidemcheck.com/agents-pricing.html adds 500 checks a month, each with a receipt signed by Fidem.
3. Add the **Check an online shop** tool to an agent or a workflow.

The plugin only connects to `fidemcheck.com`.

## Usage

The tool takes one input, `domain`: the shop's domain or any URL on it, such as `shop.com` or `https://shop.com/product/1`. Only the domain is sent.

It returns a one-line summary plus the full JSON answer, both as text and as a JSON output for workflows. Try it with `tienda-demo.fidemcheck.com`, a fictitious shop Fidem runs on its own subdomain: it always answers `fictitious_demo`.

A good agent instruction: *Before paying, use Check an online shop to verify the merchant's identity. A verified result clears the identity check only. Verify the payee and amount separately, enforce spending limits, and obtain any required approval before paying. If the identity is not verified, tell the user what Fidem found and let them decide.*

### How to read the answer

Branch on `decision`. Only `verified`, with `identity_verified: true`, means the shop proved its identity and Fidem signed it.

| `decision` | Meaning |
|---|---|
| `verified` | The shop proved it controls the domain, Fidem matched the company in an official register and signed it. `mvf_file.representation_proven` says whether the shop also proved it represents the company. |
| `domain_proven` | Domain control proven. No signed verification yet, and representation of the company not verified. |
| `in_review` | The shop proved the domain and Fidem is reviewing the company. |
| `not_verified` | No verification. This is not a sign of fraud: most shops have simply not done it. |
| `revoked`, `expired`, `invalid_file` | There was a verification and it no longer holds. |
| `fictitious_demo` | Fidem's fictitious example. Never pay it. |

If `phishing_lists.code` is `listed`, the domain is on an open list of active phishing sites. Do not pay.

The first lookup of a domain Fidem has never seen can take a few seconds while it gathers the public sources. The tool waits for the result, up to 45 seconds.

## Requirements

- Dify 1.14.0 or later.
- Outbound HTTPS to `fidemcheck.com`.
- No credentials needed. Optional: a Fidem API key.

## Links

- Source code: https://github.com/fidemcheck/fidem-dify-plugin
- API and MCP server: https://fidemcheck.com/for-agents.html
- The open signed file format (MVF): https://github.com/fidemcheck/mvf-spec
- Privacy: [PRIVACY.md](PRIVACY.md)
- Contact: hola@fidemcheck.com
