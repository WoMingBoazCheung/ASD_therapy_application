
import whisper_timestamped as wsp 

WHISPER_MODEL = 'base'
WHISPER_DEVICE = 'cpu'


def transcribe_recording(file_path: str):
    """
    Performs word-by-word transcription on the audio file given 
    (.wav format preferred).

    @param file_path file path to recording
    @return transcription result, which is a JSON-like dictionary
    """
    audio = wsp.load_audio(file_path)
    model = wsp.load_model(WHISPER_MODEL, device=WHISPER_DEVICE)

    # transcription is a JSON-like dictionary that needs to be parsed
    # here we include default whisper parameters
    transcription = wsp.transcribe(model, audio,
                                   beam_size=5, best_of=5, 
                                   temperature=(0.0, 0.2, 0.4, 0.6, 0.8, 1.0))

    return transcription


def parse_transcription(transcription: dict):
    """
    Parses the result of a whisper_timestamped transcription into 
    something that can be combined with the result of diarization 
    to obtain a timeline of who said which words at which times. 

    @param 
    """
    
    # TODO
    pass

