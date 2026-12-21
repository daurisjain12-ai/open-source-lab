---
key: signoff-author
title: The sign-off check accepts a sign-off with someone else's name
labels: enhancement, needs triage, area: bot
---
The bot checks that every commit has a `Signed-off-by:` line, but it doesn't check whose name is on it. A commit by me can carry this line and still pass:

```text
Signed-off-by: Someone Else <else@example.com>
```

The Developer Certificate of Origin is a statement by the person who made the commit. So I think the sign-off should match the commit's author, and I've read that the DCO bot that many projects use checks this.

Questions for the maintainers:

1. Should the name and the email both match, or only the email?
2. Should it fail, or only warn?
3. What about a commit with two sign-offs, for example one from the author and one from a maintainer who changed it?

---
<sub>This issue was opened when the lab was set up, so that you can practise the open-source workflow. Treat it like a report from a real user.</sub>
