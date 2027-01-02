ElevenLabs takes (model `eleven_v4`), one file per line:

| file | voice | says |
|---|---|---|
| `noob_chat.mp3` | Aaron (`B6uUx2p7cRgxseOUyP6P`) | "Bro, and then I fell off the map again!" |
| `noob_kick.mp3` | Aaron | sigh (cut off, not used), "Sorry, guest... We playing friends only." sigh, "I have to kick you." |
| `noob_difficult.mp3` | Aaron | "Don't make this more difficult...", soft, no sigh, voice catching before the last word |
| `guest_friend.mp3` | Will (`bIHbv24MWmeRgasZH58o`) | "Friend" twice; only the second (1.42–2.30 s) is used |
| `mia_laugh.mp3` | Jessica (`cgSgspJ2msm6clMCkdW9`) | laughing |
| `red_laugh.mp3` | Mark (`UgBBYS2sOqTuMpoF3BR0`) | laughing |

Sound effect (model `eleven_text_to_sound_v3`): `cricket.mp3`, a funny cricket for the awkward silence; 0.10–1.42 s is used.

`build_script.py` mixes them; it makes the echo, the reverb, the join pop and the wind itself.
