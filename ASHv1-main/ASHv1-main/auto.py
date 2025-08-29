import mysql.connector
from synthesizer import synthesize
import os
# import torchaudio

def autorunner(progress_bar=None):
    # Database connection
    conn = mysql.connector.connect(
        host="localhost",  # Replace with your MySQL host
        user="root",       # Replace with your MySQL username
        password="student",  # Replace with your MySQL password
        database="ash"    # Replace with your MySQL database name
    )

    cursor = conn.cursor()

    # Fetch all speakers and their welcome speeches
    cursor.execute("SELECT id, s_name, welcome FROM main")
    speeches = cursor.fetchall()

    # Directory to save the audio files
    audio_dir = "generated_speeches"
    os.makedirs(audio_dir, exist_ok=True)

    total_speeches = len(speeches)
    for i,speech in enumerate(speeches):
        speaker_id, speaker_name, welcome_speech = speech
        audio_file_path = os.path.join(audio_dir, f"{speaker_name}_welcome.wav")
        
        # Generate the audio
        synthesize(welcome_speech,audio_file_path)
        
        # Save the generated audio file
        # torchaudio.save(audio_file_path, waveforms.squeeze(1), 22050)
        
        # Update the database with the path to the audio file
        cursor.execute(
            "UPDATE main SET audio_path = %s WHERE id = %s",
            (audio_file_path, speaker_id)
        )
        
        if progress_bar:
            progress_bar.progress((i + 1) / total_speeches)

    # Commit the changes and close the connection
    conn.commit()
    cursor.close()
    conn.close()