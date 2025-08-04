# computer_synth.py (Runs on your Mac or PC)

import serial
import pygame
import time

# --- CONFIGURATION ---

# 1. Find your Serial Port Name:
#    - Windows: It's usually 'COM3', 'COM4', etc. Check Device Manager.
#    - macOS: It's '/dev/cu.usbmodemXXXX' or similar. In terminal, type: ls /dev/cu.*
#    - Linux: It's '/dev/ttyACM0' or similar. In terminal, type: ls /dev/tty*
SERIAL_PORT = '/dev/cu.usbmodem14101'  # <-- IMPORTANT: CHANGE THIS TO YOUR PORT
BAUD_RATE = 115200

# 2. Prepare your sound files:
#    - Must be named 'note_0.wav', 'note_1.wav', etc.
#    - Must be in the same folder as this script.
NUM_NOTES = 6
# --- END CONFIGURATION ---


# Initialize Pygame Mixer for audio playback
pygame.mixer.pre_init(44100, -16, 2, 512) # Pre-initialize with good settings for low latency
pygame.init()
pygame.display.set_caption("CircuitPython Synth") # Optional: creates a small window

# Load sounds into a list
sounds = []
print("Loading sounds...")
try:
    for i in range(NUM_NOTES):
        sound_file = f"note_{i}.wav"
        print(f" - Loading {sound_file}")
        sounds.append(pygame.mixer.Sound(sound_file))
except FileNotFoundError as e:
    print("\nERROR: Sound file not found!")
    print(f"Make sure '{e.filename}' is in the same folder as this script.")
    exit()

print("\nSounds loaded successfully.")
print("Attempting to connect to board...")

# Main loop to listen for serial messages
while True:
    try:
        # Establish a connection to the board
        with serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1) as ser:
            print(f"Connected to {SERIAL_PORT}. Waiting for touch messages...")
            while True:
                # Read one line from the board
                message = ser.readline().decode('utf-8').strip()

                if message and "NOTE_ON" in message:
                    # Message will be like "NOTE_ON_3"
                    try:
                        # Get the number part of the message
                        note_index = int(message.split('_')[-1])
                        if 0 <= note_index < len(sounds):
                            print(f"Received: {message}. Playing note {note_index}.")
                            # Play the sound. Pygame handles playing multiple at once!
                            sounds[note_index].play()
                    except (ValueError, IndexError):
                        # Ignore malformed messages
                        pass

    except serial.SerialException:
        print(f"Error: Could not connect to {SERIAL_PORT}.")
        print("Is the board plugged in? Is the port name correct? Retrying in 5 seconds...")
        time.sleep(5)
    except KeyboardInterrupt:
        print("\nExiting program.")
        break
