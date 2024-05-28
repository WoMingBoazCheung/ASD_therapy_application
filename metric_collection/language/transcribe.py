
import whisper_timestamped as wsp

WHISPER_MODEL = 'small'  # Available models: tiny, base, small, medium, large
WHISPER_DEVICE = 'cpu'


def transcribe_recording(file_path: str, model_name: str = 'base',
                         device: str = 'cpu') -> dict:
    """
    Performs word-by-word transcription on the audio file given
    (.wav preferred, but other formats like .m4a and .mp3 should also work).

    @param file_path : file path to recording (can be relative or absolute)
    @param model_name : name of the AI model to be used, built in ones are:
                        tiny, base, small, medium, large; or can be a path
                        to a local model or an online model on HuggingFace
    @param device : the device to run the transcription algorithm on, can
                    be the CPU or the GPU
    @return transcription result, which is a JSON-like dictionary
    """
    audio = wsp.load_audio(file_path)
    model = wsp.load_model(model_name, device=device)

    # Transcription is a JSON-like dictionary that needs to be parsed.
    # (To use default whisper parameters, add the following parameters:
    # beam_size=5, best_of=5, temperature=(0.0, 0.2, 0.4, 0.6, 0.8, 1.0))
    transcription = wsp.transcribe(model, audio)

    return transcription


def parse_transcription(transcription: dict):
    """
    Parses the result of a whisper_timestamped transcription into something
    that can be combined with the result of diarization to obtain a timeline
    of who said which words at which times.

    @param
    """

    # TODO
    pass
