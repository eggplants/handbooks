# Output template fields

This is a list of the fields you can use in output templates (`-o`), `--print`, `--match-filters`, and `--exec`. Which fields have values depends on the site and the video. You can check the fields available for a video with `yt-dlp -j URL | jq 'keys'`. The syntax was explained in [`-o`: name files with an output template](../output/template.md).

## The video itself

| Field | Type | Meaning |
|---|---|---|
| `id` | String | The video ID |
| `title` | String | The title |
| `fulltitle` | String | The title without things such as the time of a live stream |
| `alt_title` | String | An alternative title |
| `description` | String | The description |
| `display_id` | String | An alternative form of the ID |
| `ext` | String | The extension |
| `duration` | Number | The length in seconds |
| `duration_string` | String | The length (`HH:mm:ss`) |
| `webpage_url` | String | The URL of the video's page |
| `original_url` | String | The URL passed to the command |
| `license` | String | The name of the license |
| `age_limit` | Number | The age restriction |
| `categories` | List | The categories |
| `tags` | List | The tags |
| `location` | String | The place where it was filmed |
| `media_type` | String | The site's classification (`episode`, `clip`, and so on) |

## Uploader and channel

| Field | Type | Meaning |
|---|---|---|
| `uploader` | String | The uploader's name |
| `uploader_id` | String | The uploader's ID |
| `uploader_url` | String | The URL of the uploader's page |
| `channel` | String | The channel's name |
| `channel_id` | String | The channel's ID |
| `channel_url` | String | The channel's URL |
| `channel_follower_count` | Number | The number of the channel's subscribers |
| `channel_is_verified` | Boolean | Whether the channel is verified |
| `creators` | List | The creators |

## Dates

Dates are `YYYYMMDD` in UTC, and timestamps are UNIX time.

| Field | Type | Meaning |
|---|---|---|
| `upload_date` | String | The upload date |
| `timestamp` | Number | The time it became viewable |
| `release_date` | String | The release date |
| `release_timestamp` | Number | The time it was released |
| `release_year` | Number | The year it was released |
| `modified_date` | String | The date of the last change |
| `modified_timestamp` | Number | The time of the last change |
| `epoch` | Number | The time extraction finished |

## Counts

| Field | Type | Meaning |
|---|---|---|
| `view_count` | Number | The view count |
| `like_count` | Number | The number of likes |
| `comment_count` | Number | The number of comments |
| `repost_count` | Number | The number of reposts |
| `save_count` | Number | The number of times it was saved |
| `concurrent_view_count` | Number | The number of people watching now |
| `average_rating` | Number | The average rating |

## Status

| Field | Type | Meaning |
|---|---|---|
| `live_status` | String | One of `not_live`, `is_live`, `is_upcoming`, `was_live`, and `post_live` |
| `is_live` | Boolean | Whether it is live now |
| `was_live` | Boolean | Whether it was originally a live stream |
| `availability` | String | One of `public`, `unlisted`, `private`, `needs_auth`, `subscriber_only`, and `premium_only` |
| `playable_in_embed` | String | Whether it can be played when embedded |

## The selected format

These are fields that correspond to the columns of the `-F` table, and they can also be used in format filters ([`-f` filters: narrow formats by condition](../format/filter.md)).

| Field | Type | Meaning |
|---|---|---|
| `format_id` | String | The format ID |
| `format` | String | A description of the format |
| `format_note` | String | A note about the format |
| `resolution` | String | The resolution |
| `width`, `height` | Number | The width and height |
| `fps` | Number | The frame rate |
| `vcodec`, `acodec` | String | The video and audio codecs |
| `tbr`, `vbr`, `abr` | Number | The bitrate of the whole, the video, and the audio (kbps) |
| `asr` | Number | The audio sampling rate |
| `audio_channels` | Number | The number of audio channels |
| `filesize` | Number | The file size (bytes) |
| `filesize_approx` | Number | The approximate file size |
| `protocol` | String | The download method |
| `container` | String | The kind of container |
| `dynamic_range` | String | The dynamic range |
| `language` | String | The language |

## Playlists

| Field | Type | Meaning |
|---|---|---|
| `playlist` | String | The playlist's title, or its ID if it has none |
| `playlist_id` | String | The playlist's ID |
| `playlist_title` | String | The playlist's title |
| `playlist_index` | Number | The number within the playlist |
| `playlist_autonumber` | Number | The running number among the videos to be downloaded |
| `playlist_count` | Number | The number of videos in the playlist |
| `n_entries` | Number | The number of videos selected for download |
| `playlist_uploader` | String | The playlist's creator |
| `playlist_uploader_id` | String | The ID of the playlist's creator |
| `playlist_channel` | String | The name of the playlist's channel |
| `playlist_channel_id` | String | The ID of the playlist's channel |
| `playlist_webpage_url` | String | The URL of the playlist's page |

## Numbers and extractor

| Field | Type | Meaning |
|---|---|---|
| `autonumber` | Number | A number that increases with each download. It is padded with zeros to five digits |
| `video_autonumber` | Number | A number that increases with each video |
| `extractor` | String | The extractor's name |
| `extractor_key` | String | The extractor's key |
| `webpage_url_domain` | String | The domain of the video's page |
| `webpage_url_basename` | String | The last part of the URL of the video's page |

## Chapters, series, and music

These have values only when the site has the information.

| Field | Type | Meaning |
|---|---|---|
| `chapter`, `chapter_number`, `chapter_id` | | The title, number, and ID of the chapter the video belongs to |
| `series`, `series_id` | String | The series' title and ID |
| `season`, `season_number`, `season_id` | | The season's title, number, and ID |
| `episode`, `episode_number`, `episode_id` | | The episode's title, number, and ID |
| `track`, `track_number`, `track_id` | | The song name, track number, and ID |
| `artists`, `artist` | List, string | The artists |
| `album`, `album_type` | String | The album's title and type |
| `album_artists`, `album_artist` | List, string | The album's artists |
| `genres`, `genre` | List, string | The genres |
| `composers`, `composer` | List, string | The composers |
| `disc_number` | Number | The disc number |

For fields that exist as both a list and a string, the string is the list joined with commas and spaces.

## Fields usable only in particular situations

| Field | Where it can be used | Meaning |
|---|---|---|
| `section_title`, `section_number`, `section_start`, `section_end` | `--download-sections`, and `chapter:` of `--split-chapters` | The section's title, number, start, and end |
| `filepath` | At the `post_process` and `after_move` stages | The absolute path of the finished file |
| `filename` | `--print` | The file name determined by the output template |
| `urls` | `--print` | The URLs of the data of the selected formats |
| `formats_table` | `--print` | The same table as `-F` |
| `subtitles_table`, `automatic_captions_table` | `--print` | Tables of subtitles |
| `thumbnails_table` | `--print` | A table of thumbnails |
| `start_time`, `end_time`, `category`, `categories`, `name`, `category_names`, `type` | `--sponsorblock-chapter-title` | Information about SponsorBlock segments |
