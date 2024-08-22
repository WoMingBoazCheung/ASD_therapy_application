# Libraries and Technologies Used

The libraries and tools that this phase of the project settled on are chosen to fulfill the requirements to obtain the metrics specified. If more metrics are added in the future, and that they need more data extrapolated from the recordings of the therapy sessions, then the current set of libraries may be subject to addition or change.

Below is a documentation of all the libraries that were considered for the software, and the libraries that were eventually selected, along with details for all of them.

## Audio Processing

Because of the metrics that we are implementing for this phase of the project (especially beacause of Language Complexity), instead of a typical audio transcription library, where the library gives a timestamped transcription of sentences / segments, we need a timestamped word-by-word transcription instead.

Also, the voices of the therapist & the patient needs to be distinguished from each other, thus we not only need to be able to transcribe what is being said word-by-word, but also need to be able to assign different voices in the recording to a distinct speaker (aka. speaker diarization), and then identify which voices are the patients'.

Some resources on speaker diarization:
- https://speechprocessingbook.aalto.fi/Recognition/Speaker_Diarization.html
- https://arxiv.org/pdf/2101.09624
- https://arxiv.org/pdf/2203.15974
- https://research.google/blog/accurate-online-speaker-diarization-with-supervised-learning/
- https://github.com/lablab-ai/Whisper-transcription_and_diarization-speaker-identification-/tree/main
- https://www.youtube.com/watch?v=37R_R82lfwA

### Diarization : [Diart](https://github.com/juanmc2005/diart)

Library for real-time speaker diarization, it can indeed be pretty useful if we decide to use its features later on. But for now, since we also need to transcribe the audio as well, this library is not needed as of yet.

### Diarization: [Pyannote-Audio](https://github.com/pyannote/pyannote-audio) **(chosen)**

Library for speaker diarization with timestamps that we could parse, and is more accurate than its competitors according to its GitHub page.

### Transcription: [speech_recognition](https://github.com/Uberi/speech_recognition)

Generic transcription library that includes many sub-libraries to transcribe audio recordings, but none of them provide a word-by-word transcription. Thus it is not chosen despite its popularity. But if we do find any augmentations of the sub-libraries included that allows for word-by-word transcription, then it would be worth checking out.

### Transcription: [Whisper-Timestamped](https://github.com/linto-ai/whisper-timestamped)  **(chosen)**

This library is an augmentation of the Whisper library from OpenAI, and provides a word-by-word AND segment-by-segment transcription of an audio recording, which is why this library was chosen.

### Also: [WhisperX](https://github.com/m-bain/whisperX)

This is a library that was not used in the software, but is worth taking a look at, since it not only provides speaker diarization, but also a word-by-word transcription of an audio recording. This library is discovered later, thus it is worth considering whether or not to switch to this one.

## Visual Processing

Because of the metrics that we are implementing for this phase of the project, we only needed ML algorithms that can predict where the people in a video are looking at, which is called gaze estimation.

Most existing libraries that perform gaze estimation have specific requirements, such as the person's face being always directly facing the camera, or that the person be wearing an eye tracker. However, this is not the type of gaze estimation that we were looking for. What we are looking for is a library that can estimate where a person in a video is looking at ... [TODO]

Below are 2 libraries found that can perform such a kind of gaze estimation. Both libraries are used in the software, and the user can pick which library is used when processing a recording.

### [Gaze360](https://github.com/erkil1452/gaze360) (by MIT)

...

### [GazeNet](https://github.com/kyotovision-public/dynamic-3d-gaze-from-afar) (by Kyoto University)

... 
