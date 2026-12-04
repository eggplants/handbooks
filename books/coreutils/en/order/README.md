# Sorting and duplicates

Find the client that appears most often in a log. Find the lines that appear in only one of two lists. Remove duplicate lines. All of these rest on a single operation: sorting lines. Once `sort` gathers identical lines next to each other, `uniq` can handle the duplicates. Two sorted files can be matched by `comm` and `join`.

In other words, most commands in this chapter assume that their input is already sorted. To read the results correctly, the ordering rules (the locale) must be the same as those `sort` used.
