# Software Design and Architecture

The software is mainly comprised of two parts, the backend for processing recordings and calculating the metrics from the processed data, and the frontend for keeping track of patients and the therapy sessions that they have participated in, as well as tracking the long term progress of each patient.

## Backend

### Audio Processing & Language Metrics

The architecture for processing the audio of the therapy recording, and for extrapolating metrics can be described with the following graph:

![Audio Processing Architecture](assets/architecture_audio.png)

Details:

- In order to distinguish between the voice of therapists and the voice of patients, the software requires that all therapists provide a short sample recording of their voice beforehand. They are submitted as files in the frontend.

- The recording for the therapy session and the therapist voice samples (no matter if they're video or audio, or of any format) are converted into audio via an installed `ffmpeg` module. This still happens in the frontend, and a temporary directory is created to hold the temporary files using the `tempfile` Python built-in module.

- To make sure that each person retains the same 'voice ID' from our diarization algorithm, the audio samples of all the therapists are simply stitched at the front of the audio of the actual therapy session (with a gap in between). This happens in `metric_collection/language/preprocessing.py` within the `preprocess_recording()` function.

- Within the same function, the stitched audio is passed to `diarize_recording()` within `metric_collection/language/diarize.py`, and `transcribe_recording()` within `metric_collection/language/transcribe.py` respectively, to diarize the audio and to transcribe the audio.

- The results from the two functions are combined using custom algorithms written in `metric_collection/language/preprocessing.py` to obtain word-by-word and segment-by-segment diarized transcriptions for the session (i.e. each word & segment spoken has a speaker ID attached to identify who spoke it).

- This combined result, along with other metadata, are passed into metric functions (which all take the same type of input as what `preprocess_recording()` outputs so that we can iteratively run all of them) to obtain different metrics.
    - Note that the metric functions in `metric_collection/language/metrics.py` are designed for the possibility of multiple patients and/or therapists. Because our frontend as of now only supports sessions with one therapist and one patient, it uses the metric functions in `metric_collection/language/metrics_one.py` instead.

### Video Processing & Behavioral Metrics

The architecture for processing the video of the therapy recording, and for extrapolating metrics can be described with the following graph:

![Video Processing Architecture](assets/architecture_video.png)

Details:

- ... [TODO]

## Frontend

... [TODO]
