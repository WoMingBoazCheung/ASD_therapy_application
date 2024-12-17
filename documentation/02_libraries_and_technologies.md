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

### [Diart](https://github.com/juanmc2005/diart) (diarization)

Library for real-time speaker diarization, it can indeed be pretty useful if we decide to use its features later on. But for now, since we also need to transcribe the audio as well, this library is not needed as of yet.

### [Pyannote-Audio](https://github.com/pyannote/pyannote-audio) (diarization, **chosen**)

Library for speaker diarization with timestamps that we could parse, and is more accurate than its competitors according to its GitHub page.

### [child-adult-diarization](https://github.com/usc-sail/child-adult-diarization) (diarization, **chosen**)

Model for speaker diarization and training of the model. Much faster than pyannote-audio and is more accurate according to recent tells.

### [speech_recognition](https://github.com/Uberi/speech_recognition) (transcription)

Generic transcription library that includes many sub-libraries to transcribe audio recordings, but none of them provide a word-by-word transcription. Thus it is not chosen despite its popularity. But if we do find any augmentations of the sub-libraries included that allows for word-by-word transcription, then it would be worth checking out.

### [Whisper-Timestamped](https://github.com/linto-ai/whisper-timestamped)  (transcription, **chosen**)

This library is an augmentation of the Whisper library from OpenAI, and provides a word-by-word AND segment-by-segment transcription of an audio recording, which is why this library was chosen.

### Also: [WhisperX](https://github.com/m-bain/whisperX)

This is a library that was not used in the software, but is worth taking a look at in the future, since it not only provides speaker diarization, but also a word-by-word transcription of an audio recording. This library is discovered later, thus it is worth considering whether or not to switch to this one.

## Visual Processing

Because of the metrics that we are implementing for this phase of the project, we only needed ML algorithms that can predict where the people in a video are looking at, which is called gaze estimation.

Most existing libraries that perform gaze estimation have specific requirements, such as the person's face being always directly facing the camera, or that the person be wearing an eye tracker. However, this is not the type of gaze estimation that we were looking for. What we are looking for is a library that can estimate where a person in a video is looking at 'from a distance', based on only a video of the person.

Below are 2 libraries found that can perform such a kind of gaze estimation. Both libraries are used in the software, and the user can pick which library is used when processing a recording.

### [Gaze360](https://github.com/erkil1452/gaze360) (by MIT, [project link](http://gaze360.csail.mit.edu))

A gaze estimation algorithm that, for each frame of a video, when given the head bounding boxes and eye positions of all persons in said frame, returns a 3D vector of the direction in which they are looking at.

[Gaze360 Google Collab Demo](https://colab.research.google.com/drive/1SJbzd-gFTbiYjfZynIfrG044fWi6svbV?usp=sharing#scrollTo=JeCizhrAY4XO)

### [GazeNet](https://github.com/kyotovision-public/dynamic-3d-gaze-from-afar) (by Kyoto University)

Another gaze estimation algorithm that claims to be more accurate than Gaze360 in certain situations, because it also takes body position and body velocity into account. For each frame of a video, when given the body bounding boxes, the head bounding boxes, and optionally the body movement velocities of all persons in said frame, returns a 3D vector of the direction in which they are looking at.

### Notes on Both Libraries, and their Dependencies

Note that even though both libraries predict gaze directions as 3D vectors, since they are not mapping out the entire room in 3D space, we have no idea where the people's heads are located in 3D space (unless we employ another algorithm specifically for that), and we only know the people's head positions and eye positions on the video frames themselves. Thus in order to obtain accurate metrics from gaze estimations, we would need multiple cameras with certain placement restrictions. More details are explained in the following sections.

In order to obtain the body boxes, the head boxes, and the eye positions that the gaze estimation algorithms require, the software also utilizes the [DensePose](https://github.com/facebookresearch/detectron2/tree/main/projects/DensePose) library from [Detectron2](https://github.com/facebookresearch/detectron2). DensePose takes frames of a video as input, and returns, for each frame, the dense mesh of each person identified in the frame. From this, we can derive the body boxes, the head boxes, and the eye positions with a custom algorithm (within `metric_collection/behavior/detection/densepose_postprocessing.py`). The custom algorithm also assigns an ID to each bounding box in the video, and tracks the IDs of the people that it has detected throughout the video, even when bounding boxes of people overlap; but it cannot handle the case where the video contains cuts (e.g. when a person suddenly moves to a different place in the video), where in this case the algorithm will just assign the same person at the new position a new ID. In short, the ID algorithm keeps track of IDs based on body bounding box position, and not based on recognition of a person's appearance.

Also note that currently there's no way to distinguish a person's identity (therapist or patient or other) visually, unless either the software provides a way for the therapist to specify who's who manually, or the software could assume that the first person that appears in the video is a therapist or a patient (or let the therapist specify it). See future work for details.

Extra Materials:
- A paper that surveys several approaches used for gaze estimation (https://arxiv.org/pdf/2108.05479)

## GUI

For the GUI library, we will be using [PyQt6](https://pypi.org/project/PyQt6/), which provides lots of built-in GUI widgets for use in our software, and also enables us to embed matplotlib graphs as visualizations of results.

Imporant resources:
- Tutorials (https://www.pythonguis.com/pyqt6/)
- Documentation (https://www.riverbankcomputing.com/static/Docs/PyQt6/index.html)

Resources on embedding matplotlib plots in a PyQt6 widget:
- https://matplotlib.org/stable/gallery/user_interfaces/embedding_in_qt_sgskip.html
- https://www.pythonguis.com/tutorials/plotting-matplotlib/

Visualization used: https://matplotlib.org/stable/gallery/lines_bars_and_markers/broken_barh.html#sphx-glr-gallery-lines-bars-and-markers-broken-barh-py
