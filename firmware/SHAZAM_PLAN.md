# Song recognition plan

**Do next:** [step 1](#1-get-a-reference-working-on-the-computer). It needs only your computer and about 20 songs you have as files.

**Goal:** the Teensy names the song that is playing, offline, from a library you built. You write the code. This file gives the order and the tests.

**Before step 5:** finish [FFT plan](FFT_PLAN.md) steps 1 to 4. Recognition reuses that 4096 FFT, so it needs no second one.

| Steps | What you get |
| --- | --- |
| 1 to 3 | Your own fingerprints, made and matched on the computer |
| 4 | A library file for the microSD card |
| 5 to 6 | The Teensy names songs |
| 7 | Learn mode, for songs you only stream |
| 8 | Title and artist on the screen |

```
4096 FFT --> every 4th result --> peaks --> pairs --> hashes --> look up on microSD --> vote --> title
(have it)    (43 per second)      (step 2)  (step 2)  (step 2)   (steps 4, 5)           (step 3)
```

**Numbers marked "start" are starting guesses.** Tune them with the tests.

---

## How it works

1. The loudest points in a spectrum over time (peaks) survive volume changes and most noise.
2. Two peaks and the time between them make one **hash**. One hash is common to many songs.
3. The right song gives many hashes that all agree on the **same time offset**. Wrong songs give scattered offsets.

Step 3 is the whole trick. Read Wang's paper (in [sources](#sources)) before writing code.

---

## Settings to start with

| Setting | Start | Why |
| --- | --- | --- |
| Audio | 44.1 kHz, mono, (L + R) / 2 | Same as the FFT plan |
| FFT | 4096, Hann | Already running. Bins are 10.77 Hz apart |
| Frame | Every 4th FFT result: 1024 samples, 23.2 ms | 43 frames per second |
| Bins used | 28 to 464 (about 300 to 5000 Hz) | Fits in 9 bits |
| Hashes | 20 to 30 per second | Close to audfprint's default of 20 |
| Pairs per peak | 3 | Raises or lowers the hash count |
| Listening window | 5 to 10 s | Longer is surer, but slower |

**Hash:** first bin (9 bits), second bin (9 bits), frames between them (6 bits, 1 to 63). That is 24 bits.

**Library entry, 8 bytes:** hash (32 bits), song number (16 bits), frame number (16 bits, enough for 25 minutes).

**Size:** at 20 hashes per second, a 3.5 minute song is about 34 KB. 1,000 songs is about 34 MB. (Calculated.)

---

## Steps

### 1. Get a reference working on the computer
1. Install [audfprint](https://github.com/dpwe/audfprint) and build a library from 20 songs.
2. Cut 5 s clips from the middle of several songs and match them.

**Check:** it names every clip. You now have a known-good answer to compare your code with.

---

### 2. Turn audio into hashes, in plain C++
Do not include `Arduino.h`. The computer and the Teensy must run the **same** peak and hash code, or their hashes will not match.

1. Convert each song to raw 44.1 kHz mono 16-bit samples with ffmpeg.
2. Run the 4096 FFT every 1024 samples and keep the log of the power.
3. A peak is louder than every neighbour within a box, for example 10 bins and 5 frames each way.
4. Keep only the strongest peaks, so quiet and loud passages give similar counts.
5. Pair each peak with the next 3 peaks inside 63 frames, and pack each pair into a hash.

- **Trap:** a peak needs future frames to be confirmed. Keep a small ring of past frames, and give the peak the time of its own frame, not the current one.
- **Trap:** a fixed loudness threshold breaks when the level changes. Compare with the recent average.
- **Trap:** the computer's FFT library and CMSIS can differ slightly. Peak positions should still agree. Compare those, not raw values.

**Check:** the same file at half volume gives nearly the same hashes. A 1001.3 Hz sine only ever gives peaks at bin 93.

---

### 3. Match on the computer
1. Put all library entries in memory, sorted by hash.
2. For each hash in the clip, find every entry with the same hash.
3. For each one, compute `library frame - clip frame`.
4. Count how many share the same song **and** the same difference, give or take 1 frame.
5. The highest count wins, if it passes a threshold and clearly beats second place.

audfprint's author treats more than 5 or 6 agreeing hashes as a true match. Start there.

**Check:**
- Clips from your 20 songs are named correctly, and as often as audfprint does it.
- Clips from songs **not** in the library give "no match". Test this as hard as the first one.

---

### 4. Write the library file
Split the entries into 65,536 buckets, so the Teensy can jump straight to the right place.

| File | Contents |
| --- | --- |
| `index.bin` | Where each bucket starts. 4 bytes each, 256 KB, loaded into Teensy RAM |
| `entries.bin` | All entries, sorted by bucket, then by hash |
| `songs.bin` | One fixed-size record per song: title and artist. Song n is at n x record size |

- **Trap:** if the bucket is just the first 16 bits of the hash, some buckets get huge. Scramble the hash first. Multiplying by an odd number and keeping 24 bits never makes two hashes collide.
- Put a version number in the file header. Change it whenever a setting in this plan changes, because old hashes then stop matching.

**Check:** the step 3 tests give the same answers when they read these files instead of memory. Print the largest bucket.

---

### 5. Look up on the Teensy
1. Use the built-in microSD slot. It shares no pins with the LEDs or audio.
2. Put `index.bin` in RAM2 (`DMAMEM`), which has 512 KB.
3. Hard-code hashes from one clip and run the lookup and vote.

- **Trap:** a card read blocks. Do one lookup per pass of `loop()`, so the LEDs keep moving.
- **Trap:** size the audio queue for the slowest read. See [reading samples](../docs/design/AUDIO.md#reading-samples).

**Check:** same song and same count as the computer. Print the longest single read in microseconds.

---

### 6. Recognize live audio
1. Feed every 4th 4096 FFT result to the hash code.
2. Keep the last 5 to 10 s of hashes and vote about once per second.
3. Show a song only after two votes in a row agree.
4. Clear it after a stretch of silence or no match.

It always listens, so no button is needed.

**Check:** play 20 library songs and 20 others. Write down right, wrong and missed for each group. Then watch the LEDs during lookups for stutter.

---

### 7. Learn mode
For songs you only stream. The Teensy hashes the live audio and sends the hashes to the computer over USB. No audio is stored.

1. The computer starts and stops learning at each track change, and saves the title and artist with the hashes.
2. Rebuild the library files from step 4 with the new songs added.
3. Copy them to the card.

- Turn off crossfade in the player, or two songs mix together.
- It runs in real time: 100 songs of 3.5 minutes is about 6 hours.
- If it hums with USB plugged in, see [If it hums](../docs/design/AUDIO.md#if-it-hums).
- Check your streaming service's terms. Spotify's ban recording, and do not say how they treat fingerprints.

**Check:** learn a song you also have as a file. Each version must recognize the other.

---

### 8. Send it to the screen
1. Send title and artist as one line of text over the serial link at 115200 baud, only when the song changes.
2. The screen's own controller draws it.

Pins and connector come from the main board design. They are not final.

**Check:** the LEDs do not stutter when the title changes.

---

## Where the songs come from

| Source | Works? |
| --- | --- |
| Files without copy protection: CD rips, Bandcamp, iTunes Store purchases | Yes, fastest |
| Streaming through the Denon, with learn mode | Technically yes, in real time |
| Spotify's downloaded songs | No. They are encrypted and only open in Spotify |
| 30 second previews from Apple or Deezer | No. Their terms ban saving them or building a database |

A remaster, live version or remix is a different recording. It may not match the original.

---

## Sources

| Step | Read |
| --- | --- |
| All | Avery Wang, "An Industrial-Strength Audio Search Algorithm" (2003). The Shazam paper |
| 1 to 3 | [audfprint](https://github.com/dpwe/audfprint), MIT licence |
| 2 | [FFT plan, step 4](FFT_PLAN.md#4-window-and-fft) |
| 5 | [Teensy 4.1 page](https://www.pjrc.com/store/teensy41.html), memory and SD sections |

**Patents:** the method was patented (US 6,990,453 and US 7,627,477). Check their status before selling or publishing a product.
