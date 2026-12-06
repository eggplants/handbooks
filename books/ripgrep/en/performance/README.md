# Speed and resources

When you use `rg` on a large repository, it often feels faster than `grep -r`. This speed comes from a combination of several design choices. Most of the settings that affect speed are decided automatically by `rg` to suit the situation, so you do not have to do anything. This chapter collects pointers for when you want to decide for yourself instead of leaving it to the automatic judgment.

You decide three things yourself: the number of threads used for the search, how files are read (whether to use a memory map), and the upper limit on the size of the regular expression. This chapter also explains how the speed changes when you use PCRE2.
