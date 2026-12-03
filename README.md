# Fidem shop check for Dify

Source of the Fidem tool plugin for [Dify](https://dify.ai). It lets a Dify agent or workflow check which company runs an online shop before paying it: the company the website names, whether it is in an official register (EU VIES, UK Companies House), domain age, first archived copy, TLS certificate, stated return window, open phishing lists and whether robots.txt lets AI agents in, each with its source and date. Free, and no API key needed.

- Plugin code and its README: [`fidem/`](fidem/)
- Privacy: [`fidem/PRIVACY.md`](fidem/PRIVACY.md)
- Fidem API and MCP server: https://fidemcheck.com/for-agents.html

## Build and test

```bash
python -m unittest discover -s tests            # needs httpx
dify plugin package ./fidem -o fidem-0.0.1.difypkg   # dify-plugin-daemon CLI
```

MIT licence. Fidem, hola@fidemcheck.com.
