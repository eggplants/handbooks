# Language and regional settings

The voicemail prompts and the `Directory()` prompts all play in English. On the phones of an office in Japan, English prompts confuse the people who call. Asterisk keeps its prompt sounds in a separate directory for each language, and the language can be switched for each call.

This chapter covers how to switch the language of the prompt sounds, and how the applications that read out numbers and dates differ in their support from language to language. The environment of this book has the English (`en`) and Japanese (`ja`) sound packages installed.

The copyright and license of the Japanese sound package (`asterisk-core-sounds-ja`) are stated in `LICENSE-asterisk-core-ja-1.6.1`, which comes with the package. Check it when you consider redistribution or commercial use.

For analog phones and ISDN lines (the DAHDI drivers), the signaling specifications (ring tones, how caller ID is sent, and so on) differ by country and region, and you configure them for your region in `chan_dahdi.conf` and other files. This book covers only SIP, and this part needs physical hardware, so it was not verified by running it.
