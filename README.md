# Audio to MIDI Converter (V1)

A Python script that analyzes a monophonic audio file, extracts frequencies (pitch tracking with pYIN), cleans the data, and generates a MIDI score.

---

## How it works

1. Place an audio file in the root directory.
2. Edit the filename in `analyzer.py`.
3. Run the script:

```bash
python analyzer.py
```

4. Retrieve your `melody.mid` file.

---

## Installation

```bash
pip install -r requirements.txt
```

---

## Theory / DSP Concepts

This project is based on digital signal processing (DSP) concepts:

### Librosa (Pitch Extraction)
Uses the pYIN (Probabilistic YIN) algorithm to estimate the fundamental frequency of audio ($f_0$).  
This helps distinguish real musical notes from noise or silence.

### A440 Standard
Frequency-to-note conversion is based on the modern tuning standard, where A4 = 440 Hz.

The MIDI conversion follows the formula:

$$
m = 69 + 12 \cdot \log_2\left(\frac{f}{440}\right)
$$

This is handled automatically by the library.

### MIDI (Notation System)
Uses the international note system (C, D, E, F, G, A, B), where A corresponds to La (A = La).

### MIDI Generation (MIDIUtil)
Uses `MIDIUtil` to build and export the cleaned note sequence into a `.mid` file compatible with any DAW.

---

## Output

- `melody.mid` → generated MIDI file
- Compatible with any digital audio workstation (Ableton, FL Studio, Logic, etc.)

---

## Author

Ansodw,
Made with love ♥ ♫ 