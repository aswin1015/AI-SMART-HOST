import whisper
import sounddevice as sd
import numpy as np
import os
import keyboard

# Output file to store transcriptions
output_file = "transcribed_text.txt"

def write_to_file(text):
    """Write the recognized text to the output file."""
    with open(output_file, "a") as file:
        file.write(text + "\n")

def main():
    # Load the Whisper model
    model = whisper.load_model("base")

    # Buffer to store audio data
    audio_buffer = []

    def callback(indata, frames, time, status):
        if status:
            print(status)
        audio_buffer.extend(indata[:, 0])

    # Configure the audio stream
    with sd.InputStream(callback=callback, channels=1, samplerate=16000):
        print("Listening... Speak into the microphone.")
        try:
            while True:
                sd.sleep(1000)
                if keyboard.is_pressed("q"):
                    break
                if len(audio_buffer) > 16000 * 5:  # Process every 5 seconds of audio
                    audio_data = np.array(audio_buffer[:16000 * 5], dtype=np.float32)
                    audio_buffer = audio_buffer[16000 * 5:]
                    result = model.transcribe(audio_data)
                    text = result["text"]
                    print(f"You said: {text}")
                    write_to_file(text)
        except KeyboardInterrupt:
            print("\nStopped listening. Exiting the program.")

if __name__ == "__main__":
    main()