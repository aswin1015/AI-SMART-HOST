# from transformers import FastSpeech2ConformerTokenizer, FastSpeech2ConformerModel, FastSpeech2ConformerHifiGan, pipeline
from transformers import FastSpeech2ConformerHifiGan, pipeline
import soundfile as sf
# import torchaudio
# from speechbrain.inference.TTS import FastSpeech2
# from speechbrain.inference.vocoders import HIFIGAN

# def synthesize(input_text, audio_file_path):
#     fastspeech2 = FastSpeech2.from_hparams(source="speechbrain/tts-fastspeech2-ljspeech", savedir="pretrained_models/tts-fastspeech2-ljspeech")
#     hifi_gan = HIFIGAN.from_hparams(source="speechbrain/tts-hifigan-ljspeech", savedir="pretrained_models/tts-hifigan-ljspeech")
#     # hifi_gan = HIFIGAN.from_hparams(source="pretrained_models/tts-hifigan-ljspeech")

#     # Run TTS with text input
#     mel_output, durations, pitch, energy = fastspeech2.encode_text(
#     [input_text],
#     pace=1.0,        # scale up/down the speed
#     pitch_rate=1.0,  # scale up/down the pitch
#     energy_rate=1.0, # scale up/down the energy
#     )
#     print(f"mel_output shape: {mel_output.shape}")
#     # Running Vocoder (spectrogram-to-waveform)
#     waveforms = hifi_gan.decode_batch(mel_output)
#     print(f"waveforms shape: {waveforms.shape}")
#     # Save the waverform
#     torchaudio.save(audio_file_path, waveforms.squeeze(1), 22050)
#    # write(audio_file_path,22050,waveforms.squeeze(1).cpu().numpy())

def synthesize(input_text,audio_file_path):
    vocoder = FastSpeech2ConformerHifiGan.from_pretrained("espnet/fastspeech2_conformer_hifigan")
    synthesiser = pipeline(model="espnet/fastspeech2_conformer", vocoder=vocoder)
    speech = synthesiser(input_text)
    sf.write(audio_file_path, speech["audio"].squeeze(), samplerate=speech["sampling_rate"])
# def synthesize(input_text,audio_file_path):
#     tokenizer = FastSpeech2ConformerTokenizer.from_pretrained("espnet/fastspeech2_conformer")
#     inputs = tokenizer(input_text, return_tensors="pt")
#     input_ids = inputs["input_ids"]

#     model = FastSpeech2ConformerModel.from_pretrained("espnet/fastspeech2_conformer")
#     output_dict = model(input_ids, return_dict=True)
#     spectrogram = output_dict["spectrogram"]

#     hifigan = FastSpeech2ConformerHifiGan.from_pretrained("espnet/fastspeech2_conformer_hifigan")
#     waveform = hifigan(spectrogram)

#     sf.write(audio_file_path, waveform.squeeze().detach().numpy(), samplerate=22050)
# synthesize("Good morning to everyone present here today I am going to present a speech on global warming.","hello2.wav")