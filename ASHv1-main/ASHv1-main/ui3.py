import streamlit as st
import mysql.connector
from mysql.connector import Error
import pandas as pd
from project_llm import generate_response, description_llm,conclusion_llm, speaker_intro
from auto import autorunner
from synthesizer import synthesize
import os
import subprocess
from keywords import response_from_keywords
from pydub import AudioSegment
import base64
import time
import torch

torch.classes.__path__ = []

# Configure the Streamlit app
st.set_page_config(page_title="ASH App", layout="wide")

# Database connection
try:
    conn = mysql.connector.connect(
        host="localhost",  # Replace with your MySQL host
        user="root",       # Replace with your MySQL username
        password="student",  # Replace with your MySQL password
        database="ash"    # Replace with your MySQL database name
    )
except Error as e:
    st.error(f"Error connecting to MySQL: {e}")


cursor = conn.cursor()

# Sidebar Navigation
pages = ["Home", "Insert Details", "Update Details", "Display","Generate"]
page = st.sidebar.radio("Navigate", options=pages)

if page == "Home":
    # Home Page
    st.title("ASH")
    st.header('Speaker')
    def play_audio(file_path):
        audio = AudioSegment.from_wav(file_path)
        duration = len(audio) / 1000
        # st.success(f"Duration of the audio: {duration} seconds")
        with open(file_path, "rb") as audio_file:
            audio_bytes = audio_file.read()
            encoded_audio = base64.b64encode(audio_bytes).decode()
        audio_html = f"""
        <audio autoplay>
            <source src="data:audio/wav;base64,{encoded_audio}" type="audio/wav">
        </audio>
        """
        st.markdown(audio_html, unsafe_allow_html=True)
        return duration
    cursor.execute("SELECT s_name, audio_path FROM main")
    speakers = cursor.fetchall()
    speaker_names = [speaker[0] for speaker in speakers]
    selected_speaker = st.selectbox("Select Speaker", speaker_names)
    if st.button("Play Audio"):
        # Find the audio path for the selected speaker
        audio_path = next((speaker[1] for speaker in speakers if speaker[0] == selected_speaker), None)
        if audio_path and os.path.exists(audio_path):
            # Play the audio file
            dur = play_audio(audio_path)
            st.success(f"Playing audio for {selected_speaker}")
            time.sleep(dur)
            if 'process' not in st.session_state:
                st.session_state.process = None
            if st.session_state.process is None and selected_speaker != "ASH_intro" and selected_speaker != "ASH_conclusion":
                st.session_state.process = subprocess.Popen(["C:\\Users\\Hp\\Desktop\\PROJECTS\\ASH\\Integrated-v1.0\\myenv\\Scripts\\python.exe", "thank.py"])
                st.success("Started listening to the speaker.")
        else:
            st.error("Audio file not found or does not exist")
    st.header('Listner')
    
    if st.button("Stop Listening"):
        if st.session_state.process is not None:
            st.session_state.process.terminate()
            st.session_state.process = None
            st.success("Stopped listening to the speaker.")

            # Read the transcribed text from the file
            with open("transcribed_text.txt", "r") as file:
                input_text = file.read()
            
            # Call the response_from_keywords function
            response_from_keywords(input_text)
            
            # Clear the contents of transcribed_text.txt
            open("transcribed_text.txt", "w").close()

            response_audio_path = "generated_speeches/response.wav"
            if os.path.exists(response_audio_path):
                play_audio(response_audio_path)
                st.success("Playing response audio.")
            else:
                st.error("Response audio file not found.")
        else:
            st.warning("Not currently listening to the speaker.")
        

elif page == "Insert Details":
    # Insert Details Page
    st.header("Insert Details") 

    # Input fields
    event = st.text_input("Event")
    name = st.text_input("Name")
    roles = ['Plenary Speaker','Keynote Speaker','Guest Speaker','Closing Speaker']

    # Dropdown selection
    role = st.selectbox("Select Role", roles)
    achievements = st.text_input("Achievements")

    if st.button("Submit"):
        if name and role and achievements:
            text = speaker_intro(name, role, achievements,event)
            # text = 'hello'
            st.markdown(text)
            if conn:
                try:
                    cursor.execute(
                        "INSERT INTO main (s_name, s_role, s_achievements, welcome) VALUES (%s, %s, %s, %s)",
                        (name, role, achievements, text)
                    )
                    conn.commit()
                    st.success(f"Details Inserted:\nName: {name}\nRole: {role}\nAchievements: {achievements}")
                except mysql.connector.IntegrityError:
                    st.error("Duplicate entry! The same Name and Role already exist.")
                except Error as e:
                    st.error(f"Error: {e}")
        else:
            st.error("Please fill all the fields before submitting!")

elif page == "Update Details":
    # Update Details Page
    st.header("Update Details")
    roles = ['Plenary Speaker','Keynote Speaker','Guest Speaker','Closing Speaker']
    # Input fields for old and new details
    event = st.text_input("Event")
    old_name = st.text_input("Old Name")
    old_role = st.selectbox("Select Role", roles, key=1)
    new_name = st.text_input("New Name")
    new_role = st.selectbox("Select Role", roles, key=2)
    new_achievements = st.text_input("New Achievements")

    if st.button("Update"):
        if old_name and old_role and new_name and new_role and new_achievements:
            if conn:
                text = speaker_intro(new_name, new_role, new_achievements, event)
                # text='hello'
                st.markdown(text)
                try:
                    # Check if old details exist
                    cursor.execute(
                        "SELECT * FROM main WHERE s_name = %s AND s_role = %s",
                        (old_name, old_role)
                    )
                    data = cursor.fetchone()
                    if data:
                        # Update with new details
                        cursor.execute(
                            """
                            UPDATE main
                            SET s_name = %s, s_role = %s, s_achievements = %s, welcome = %s
                            WHERE s_name = %s AND s_role = %s
                            """,
                            (new_name, new_role, new_achievements, text, old_name, old_role)
                        )
                        conn.commit()
                        # Synthesize new speech for the updated user
                        audio_dir = "generated_speeches"
                        os.makedirs(audio_dir, exist_ok=True)
                        audio_file_path = os.path.join(audio_dir, f"{new_name}_welcome.wav")
                        synthesize(text, audio_file_path)

                        # Update the database with the new audio path
                        cursor.execute(
                            "UPDATE main SET audio_path = %s WHERE s_name = %s AND s_role = %s",
                            (audio_file_path, new_name, new_role)
                        )
                        conn.commit()
                        st.success(f"Details Updated:\nOld Name: {old_role}\nOld Role: {old_role}\nNew Name: {new_name}\nNew Role: {new_role}\nNew Achievements: {new_achievements}")
                    else:
                        st.error("Old details not found! Please check the inputs.")
                except mysql.connector.IntegrityError:
                    st.error("Eliminate entry! The same New Name and Role already exist.")
                except Error as e:
                    st.error(f"Error: {e}")
        else:
            st.error("Please fill all the fields before updating!")
elif page == 'Display':
    st.header('Data')
    cursor.execute("SELECT * FROM main")
    data = cursor.fetchall()
    df = pd.DataFrame(data, columns = [desc[0] for desc in cursor.description])
    st.dataframe(df)

    if st.button('Delete All Data'):
        cursor.execute("DELETE FROM main")
        conn.commit()
        st.success("All data deleted successfully.")
elif page == 'Generate':
    st.header('Generate')
    des=st.text_input("Enter The Event Description")
    if st.button('Start'):
        if des:
                description_response = description_llm(des)
                conclusion_response = conclusion_llm(des)
        cursor.execute(
            "INSERT INTO main (s_name, s_role, s_achievements, welcome) VALUES (%s, %s, %s, %s) ",
            ("ASH_intro", "host", "none", description_response)
        )
        cursor.execute(
            "INSERT INTO main (s_name, s_role, s_achievements, welcome) VALUES (%s, %s, %s, %s) ",
            ("ASH_conclusion", "host", "none", conclusion_response)
        )
        conn.commit()
        st.success("Database updated with description and conclusion responses.")

        progress_bar = st.progress(0)
        autorunner(progress_bar=progress_bar)
        progress_bar.progress(1)
        st.success("Audio generation has finished")

