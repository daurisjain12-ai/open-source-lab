---
key: editorconfig
title: Add an .editorconfig file
labels: enhancement, accepted, good first issue
---
Students use VS Code, PyCharm, Sublime and other editors, and each one has its own settings for indentation, line endings and the newline at the end of a file. Pull requests then contain changes that are only spaces or line endings, which are hard to review.

An `.editorconfig` file at the top of the repository tells every editor the same settings. See https://editorconfig.org.

What to do:

- Add `.editorconfig` with: UTF-8, LF line endings, a newline at the end of every file, and no trailing spaces. Use 4 spaces for Python and 2 spaces for YAML.
- Markdown uses two spaces at the end of a line to mean a line break, so don't remove trailing spaces in `.md` files.
- In your pull request, explain what each line of your file does, and why LF line endings matter for Task 2. (Hint: think about what `git hash-object` hashes.)

---
<sub>This issue was opened when the lab was set up, so that you can practise the open-source workflow. Treat it like a report from a real user.</sub>
