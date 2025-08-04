# SPDX-FileCopyrightText: 2021 Kattni Rembor for Adafruit Industries
# SPDX-License-Identifier: MIT
"""
Cyclophone Code: Dhruv Chauhan - Aug 2025
"""
import time
import random
import board
import touchio
import usb_midi

import adafruit_midi
from adafruit_midi.note_off import NoteOff
from adafruit_midi.note_on import NoteOn

print(usb_midi.ports)
midi = adafruit_midi.MIDI(
    midi_in=usb_midi.ports[0],
    in_channel=0,
    midi_out=usb_midi.ports[1],
    out_channel=0
)
print("MIDI initialised")
print("Output channel:", midi.out_channel + 1)
print("Input channel:", midi.in_channel + 1)


# Pin configuration
pins = [2, 3, 5, 6, 8, 9]
touch_pins = [touchio.TouchIn(getattr(board, f"IO{i}")) for i in pins]

threshold_values = []
margin_offset = 700

# whole tone scale
# midi_map = ["C4", "D4", "E4", "F#4", "A4", "B4"]

# lydian pentatonic
midi_map = ["C4", "D4", "E4", "F#4", "G4", "A4"]

# Calibration
print("Starting per-pin raw-only calibration.")
for i, pin in enumerate(touch_pins):
    print(f"\nCalibrating Pin {pins[i]} ({midi_map[i]}):")

    # Countdown
    for countdown in range(3, 0, -1):
        print(f"  Get ready to touch... {countdown}")
        time.sleep(1)
    print("  Touch and hold NOW!")

    touched_samples = []
    t_start = time.monotonic()
    while time.monotonic() - t_start < 2.0:
        val = pin.raw_value
        touched_samples.append(val)
        print(f"    raw: {val}")
        time.sleep(0.05)

    max_val = max(touched_samples)
    threshold = max_val - margin_offset
    if threshold < 0:
        threshold = 0  # Avoid negative thresholds

    pin.threshold = 65535  # Disable internal .value trigger
    threshold_values.append(threshold)

    print(f"  Max raw touched: {max_val}")
    print(f"  Threshold for Pin {pins[i]} set to: {threshold}")

print("\nCalibration complete.")

# Touch state tracking
touch_states = [False] * len(touch_pins)
note_states = [False] * len(touch_pins)
note_last_registered = [0] * len(touch_pins)

# Main loop
while True:
    # Debug: show raw values (comment this out when not needed)
    print("---logging!---")
    for i, pin in enumerate(touch_pins):
         print(f"Pin {pins[i]} raw: {pin.raw_value}, threshold: {pin.threshold}")
    time.sleep(0.1)
    
    t = time.monotonic()
    
    # Turn off notes if enough time has passed
    for i, note_on in enumerate(note_states):
        if note_on and (t - note_last_registered[i]) > 0.2:
            midi.send(NoteOff(midi_map[i], 120))
            note_states[i] = False

    # Check for touches
    for i, touch in enumerate(touch_pins):
        if touch.raw_value > threshold_values[i]:
            if not touch_states[i]:
                print(f"Pin {pins[i]} touched - {midi_map[i]}")
                midi.send(NoteOn(midi_map[i], 120))
                note_states[i] = True
                touch_states[i] = True
            note_last_registered[i] = t
        else:
            touch_states[i] = False
