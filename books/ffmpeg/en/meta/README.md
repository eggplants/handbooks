# Subtitles and metadata

A video file holds more than video and audio. Subtitles are included as a further stream, and information such as the title and language is attached to the file or the streams as tags. A player can show "Japanese" in its subtitle list or offer "English" among the audio choices to switch to because it reads these.

Both subtitles and tags are tiny amounts of data compared with video and audio, and you can add or rewrite them without re-encoding. Most of the operations in this chapter are combined with `-c copy` and finish in an instant.

Subtitles come in two kinds: those held as text and those held as images. SRT, ASS, and WebVTT are text subtitles, and DVD and Blu-ray subtitles are image subtitles. Text subtitles can be converted to other text subtitles, and image subtitles to other image subtitles, but `ffmpeg` cannot convert image subtitles to text. This chapter deals with text subtitles.
