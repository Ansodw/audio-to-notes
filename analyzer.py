import librosa
import numpy as np
from midiutil import MIDIFile

audio_file = "chill-audio.wav"

y, sr = librosa.load(audio_file, sr=None)

duration = len(y) / sr

print("File loaded successfully!")
print(f"Sampling rate: {sr} Hz")
print(f"Audio duration: {duration:.2f} seconds")

max_duration = 5
if duration > max_duration:
    print(f"File too long for a quick test. Trimming to the first {max_duration} seconds...")

    y = y[:sr * max_duration]


# FREQUENCY EXTRACTION

print("Frequency analysis in progress using the pYIN algorithm...")

# The pYIN algorithm searches for the frequency that resonates the most
# We give it a lower limit (C2 = a very low C) and an upper limit (C7 = a very high C)

# f0: The list of detected frequencies
# voiced_flag: A list of "True" or "False" values indicating whether the algorithm is confident that the sound is a note and not noise
# voiced_probs: The algorithm’s confidence percentage
f0, voiced_flag, voiced_probs = librosa.pyin(
    y,
    fmin=librosa.note_to_hz('C2'),
    fmax=librosa.note_to_hz('C7'),
    sr=sr
)

# The algorithm splits the audio into tiny chunks (frames)
# When there is no sound, it returns "NaN" (Not a Number)
# We use voiced_flag (which is True when there is an actual sound) to filter out these silent parts

valid_frequencies = f0[voiced_flag]

if len(valid_frequencies) > 0:
    print(f"Detection complete! The algorithm found {len(valid_frequencies)} frames containing sound.")
    print(f"Here is the very first detected frequency: {valid_frequencies[0]:.2f} Hz")
else:
    print("No frequency detected.")


print("\nCleaning and grouping notes...")

final_notes = []
current_note = None
note_start = 0.0

# librosa.times_like creates an array giving the exact time (in seconds) of each analysis frame
times = librosa.times_like(f0, sr=sr)

for i in range(len(f0)):
    if voiced_flag[i]:
        # Conversion from raw frequency (Hz) to MIDI note.
        # The function uses the international standard A440 Hz (A4) as a reference
        # Formula: m = 69 + 12 * log2(f / 440)
        # Round to integer to smooth out fluctuations (E2 / F2)
        midi_num = round(librosa.hz_to_midi(f0[i]))
        
        if current_note is None:
            # First detected sound
            current_note = midi_num
            note_start = times[i]

        elif current_note != midi_num:
            # Note changed! Save the previous one

            note_duration = times[i] - note_start
            # ignore very shorts sounds
            if note_duration > 0.1:
                final_notes.append({
                    "note": librosa.midi_to_note(current_note),
                    "midi": current_note,
                    "start": note_start,
                    "end": times[i],
                    "duration": note_duration
                })
                
            # Start new note
            current_note = midi_num
            note_start = times[i]
    else:
        # Silence or unpitched noise
        if current_note is not None:
            # Close the ongoing note just before silence
            note_duration = times[i] - note_start

            if note_duration > 0.1:
                final_notes.append({
                    "note": librosa.midi_to_note(current_note),
                    "midi": current_note,
                    "start": note_start,
                    "end": times[i],
                    "duration": note_duration
                })
            current_note = None

print(f"Processing complete! {len(final_notes)} isolated notes detected.")
print("-" * 50)
for n in final_notes:
    print(f"Note: {n['note']:<4} | Start: {n['start']:.2f}s | End: {n['end']:.2f}s | Duration: {n['duration']:.2f}s")
print("-" * 50)


# EXPORT TO MIDI FILE
print("\nCreating MIDI file...")

# Create a MIDI object with 1 track
midi = MIDIFile(1)

# track settings
track = 0
start_time = 0
channel = 0
volume = 100

# Set tempo to 60 BPM 
# At 60 BPM, 1 beat = exactly 1 second
# This allows us to use our durations in seconds directly!
tempo = 60
midi.addTempo(track, start_time, tempo)

# Write notes into the score
for n in final_notes:
    pitch = n["midi"]
    start_seconds = n["start"]
    duration_seconds = n["duration"]
    
    # Add note
    midi.addNote(track, channel, pitch, start_seconds, duration_seconds, volume)

# Save file to disk
midi_filename = "melody.mid"
with open(midi_filename, "wb") as output_file:
    midi.writeFile(output_file)

print(f"Success! Open the file '{midi_filename}' to listen the result!")