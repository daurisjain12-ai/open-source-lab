---
key: colour-output
title: Show PASS and FAIL in colour in check.py
labels: enhancement, accepted, good first issue, area: bot
---
When `python3 tools/check.py` prints a long report, it's hard to spot the `[FAIL]` lines. Most tools print FAIL in red and PASS in green.

What to do:

- Print `[PASS]` in green and `[FAIL]` in red, using ANSI colour codes.
- Only use colour when the output goes to a terminal (`sys.stdout.isatty()`), so that the colour codes don't end up in files or in the bot's report on GitHub.
- Turn colour off when the environment variable `NO_COLOR` is set to anything other than an empty string. Read https://no-color.org to see why many tools follow this rule.
- Test it in a terminal, with `NO_COLOR=1 python3 tools/check.py <you>`, and with `python3 tools/check.py <you> > out.txt`.

---
<sub>This issue was opened when the lab was set up, so that you can practise the open-source workflow. Treat it like a report from a real user.</sub>
