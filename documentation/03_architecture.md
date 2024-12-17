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

Thus in summary, as long as we have valid **audio files** that meet the requirements for `preprocess_recording()`, we can just run the function, then take the result that it returns as input for the metric functions.

For more detailed information on the diarization models, click [here.](06_diarization_tests.md)
### Video Processing & Behavioral Metrics

The architecture for processing the video of the therapy recording, and for extrapolating metrics can be described with the following graph:

![Video Processing Architecture](assets/architecture_video.png)

Details:

- Due to the fact that neither of our gaze estimation algorithms can obtain head positions of people in 3D space, and that we only have the 2D positions of heads in the video frames (as well as the 3D gaze vectors returned from gaze estimation), if we only provide the video recording of a therapy session from one camera angle only, then this could cause inaccuracies in our metrics, especially in situations where a therapist and a patient appear to be looking at each other from one angle, while in fact they are not, since the 2D projections of the 3D vectors just happen to overlap according to the camera angle.
    - One simple solution is to have at least two cameras set at different angles, where we also make sure that they are not directly opposite each other. Thus our input would be at least two video feeds.

- Thus to process video, the software first take the video files, and converts them into their individual frames with `ffmpeg`, and stores them in a temporary directory using `tempfile`, this happens in `metric_collection/behavior/preprocessing.py` within the `preprocess_video()` function.

- The same function then runs DensePose (the specific code for which are in `metric_collection/behavior/detection/densepose_apply_net.py`) on each frame, which returns a dense mesh data of all the people identified in the frame; the software then runs a custom algorithm (in `metric_collection/behavior/detection/densepose_postprocessing.py`) to obtain the body bounding boxes, the head bounding boxes, and the eye positions of each person in each frame.

- Then, depending on which algorithm the user chooses to run, this result, along with the video frames themselves, gets passed to either Gaze360 or GazeNet (after necessary data preprocessing for either algorithm of course).

- The gaze estimation algorithm will then return 3D gaze vectors estimated for each person present in each frame of the video.

- And because we have multiple video feeds, we will end up with multiple sets of such data. All sets of data obtained are required for metric extrapolation, e.g. we can know that the therapist and the patient are paying attention / looking at each other when it is the case in all video feeds. The metric functions used are defined in `metric_collection/behavior/metrics_2.py`.

Thus in summary, as long as we have valid **video files** that meet the requirements for `preprocess_video()`, we can just run the function, then take the result that it returns as input for the metric functions.

## Frontend

PyQt6 provides a relatively intuitive way in creating a graphical application, where everything from free floating windows to buttons are widgets. We can define our own custom widgets by sub-classing pre-existing widgets, and we can also have sub-widgets inside widgets, when specifying a specific layout.

Our fronend is in a tree-like structure, like so (simplified, and not including modal dialogs for CRUD of patients and sessions):

- **Main Window**
    - **Sidebar**
        - **Add New Patient Button**
        - **Patient List** : list of patients that the app is keeping track of
    - **Overview** : either displays nothing or an interface that contains details about a patient when 
        - **Patient Overview**
            - **Labels (to display data of a patient)**
            - **Edit Patient Details Button**
            - **Add New Session Button**
            - **Session List** : list of sessions for the patient
                - **Session List Item** : clickable widgets to spawn free-floating windows to display the metrics extrapolated from a session

The `gui` module is responsible for interacting with the database, since all functions in the `metric_collection` module are designed so that they have no side effects apart from returning results.

Sometimes callback functions are needed to dynamically update the UI, which gets installed via dependency injection.

For more details on PyQt6, please see the resources on it provided in the previous chapter, especially the tutorial.
