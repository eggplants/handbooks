# Patterns

A pattern is the condition that decides whether to run an action. You have already seen comparisons (`$9 >= 400`), regular expressions used to select lines (`/login/`), and their combinations (`&&`, `||`, `!`). Two topics remain: how to write regular expressions, which describe the shape of a string, and range patterns, which select several lines at once, "from here to there."

![A pattern is true or false for each line. A range pattern stays true from the line where its start condition becomes true to the line where its end condition becomes true](../images/range.svg)
