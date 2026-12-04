# Sound files: register audio and music on hold

The announcement of an IVR menu, the notice for outside business hours, and the music that plays while callers wait in a queue are all sound files registered in MikoPBX. Register the audio you want to use here before you set anything that plays it.

"Sound files" in the menu has two tabs.

| Tab | What goes in it | Where it is used |
|---|---|---|
| Audio files | Audio for announcements and notices | The "Voice greeting" of an IVR menu, the audio for off-work times, queue announcements, the recording notification |
| Music on hold | Music that plays while callers wait | Music on hold for queues, call hold |

The sample data includes one greeting and one off-hours notice under "Audio files", and two pieces of music under "Music on hold". The audio of the greeting and the notice is not in English, so replace it with your own audio before you start operating.

## Register a file

Press "Add new sound file" and the registration screen opens. There are two ways to provide the audio: upload a file from your computer, or record on the spot with the browser's microphone.

![The sound file registration screen. After you upload a WAV file, you can play the converted result to check it](../images/screen-sound-file.jpg)

The "Upload" button sends a file from your computer to MikoPBX. When you press it and choose a file, MikoPBX receives and converts the file, and shows a playback bar and "File path". Check the name and press "Save" to register the file.

The uploaded file is converted into several formats that Asterisk can handle and placed in `/storage`. After you register `acme-greeting.wav`, the directory looks like this.

```console
$ docker exec mikopbx ls /storage/usbdisk1/mikopbx/media/custom/
acme-greeting.alaw
acme-greeting.g722
acme-greeting.gsm
acme-greeting.sln
acme-greeting.ulaw
acme-greeting.wav
acme-greeting.webm
```

The formats are prepared in advance to avoid the load of converting on every call. Asterisk picks the file that matches the audio format the phone uses and plays it.

## Replace the music on hold

Files you register on the "Music on hold" tab become candidates for music on hold. To choose the music for each queue, use "Background music (MOH)" under the queue's "Advanced settings".

Music is protected by copyright. If you use a commercial song as music on hold, check its terms of use.

## Language of system prompts

Standard voice prompts that MikoPBX plays depending on the situation, such as "Please enter the number" and "Please hold", are provided separately from the sound files. You choose their language in "Language of system audio messages" under "General settings" ([General settings: set PBX-wide defaults](../system/general-settings.md)).
