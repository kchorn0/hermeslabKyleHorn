---
name: plain-usage-report
description: Turn a meeting or data-usage CSV report into a short plain-English summary for non-technical readers.
---

1. Run: python3 /opt/data/skills/data-science/plain-usage-report/summarize.py <path to the CSV>
2. Use ONLY facts from the script output. Never invent names, dates, or numbers.
3. Write no more than 10 short sentences in plain English. No tables or jargon. Say 'about 7 out of 10 students' instead of percentages. For unusual meetings, name the class, instructor, and date.
4. Save the summary next to the CSV as <filename>_summary.txt and show it to the user.