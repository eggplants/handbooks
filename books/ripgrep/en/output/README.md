# Showing results

Even for the same search, the form you want depends on who reads the results and why. If a person reads them, lines before and after and colors make them easier to follow. If you pass them to a script, counts or a list of files may be enough, and if another program reads them, you need a form that machines can interpret easily.

From the set of matching lines, `rg` can change the output in four directions: the standard form that lists the matching lines, a form that adds surrounding lines and adjusts the display, a form that boils the matches down to counts or a list of files, and the JSON form.

![Choose whether to output the same set of matches as lines, as counts, as a list of files, or as JSON](../images/output-modes.svg)

This chapter explains the options that adjust the standard form, the options that summarize, JSON, colors, the sort order, links, and the options that limit the amount of output, in that order.
