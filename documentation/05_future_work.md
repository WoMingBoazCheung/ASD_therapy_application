# Future Work

## General

- Currently, the software, both the frontend and the backend, only supports the processing and tracking of 1-to-1 therapy sessions, i.e. therapy sessions with only one patient and one therapist. For a more robust software solution, the software should be able to process, record, and track therapy sessions with: one therapist and multiple patients, multiple therapists and one patients (sometimes needed), multiple therapists and multiple patients (often the case for certain types of group therapy).

- In some types of therapy sessions, instead of two groups of participants (therapists and patients), there could be a third type of participant present, such as neurotypical peers in IPG (Interactive Group Play), to assist in therapy. In this case, participants of this type also need to be identified during data processing, since such participants don't needed to be tracked but are also not therapists.

## Audio & Language Processing

- The current audio diarization and transcription algorithm has trouble recognizing non-verbal utterances, and also has trouble accurately transcribing the speech of younger patients, primarily because the model for transcribing audio is trained on adult speech. Hence, it would be nice to have a custom model trained with speech from toddlers and children, and that can also identify verbal utterances that are not words (e.g. transcribing them with just "(utturance)").

## Video & Behavioral Processing

- The current video processing algorithm consists of two steps: first identifying all the people within a frame of a video, then use a gaze estimation algorithm to obtain a 3D vector of approximately where they're looking at (and in spite of this, the gaze estimation algorithm does not return the positions of all the heads of the people in 3D space, only 2D positions in the video frame returned from the first step). The model for the first step is quite a bit inaccurate at times, this is primarily because you cannot specify how many people are expected to be in the video, which results in the model sometimes saying that there are more people in the frame of the video than there should be. It would be nice to find a new model or train a custom one for this use case, where you can specify how many different people are expected to be a video.

- For the second step of the algorithm (i.e. gaze estimation), the two algorithms that are currently in use are both not as accurate as wanted. A custom model trained specifically for this use case would be nice.

- There is currently no way to distinguish between therapist and patient in a video, our current metrics do not need this, but if we do need this in the future (e.g. patient-to-therapist attention span), an algorithm needs to be designed and implemented for this step.

- A much more advanced algorithm would not only be able to identify where a patient is looking at, but also the arm and leg poses of the patient in order to identify repetitive behavioral patterns.

## Combination of Audio and Video

- Our software needs to consider the cases where after a pure auditory prompt from the therapist, the patient responds with a behavior, but not with a verbal response or utturance. A more robust software would be able to identify non-verbal responses to prompts as well, instead of just waiting for verbal responses after verbal prompts. This will provide much better insight into patient responsiveness.

- An algorithm for indentifying 'cycles of communication' and group interactions in a cycle together would be nice, similar to how the audio transcription algorithm would group sentences / segments together; this may be a bit hard to achieve without analyzing the semantics of verbal transcriptions since cycles of communication can have different structures (e.g. initiated by therapist, initiated by patient; concluded by therapist, concluded by patient), and they are often chained together with little to no time gaps in between.

## Performance & Optimization

- Currently processing video takes up a lot of memory; and the bottleneck mainly comes from VRAM if a GPU is used. The longer the video that we have to process, the more VRAM it takes, and whenever no more VRAM can be allocated for the software, the processing halts and crashes (as of right now, a GPU with 6GB of VRAM can process a video of around 25 seconds). Thus it is imperative that a solution be developed to enable the software to process a video no matter the length, since therapy sessions can oftentimes be longer than an hour.
    - Helpful resources that may be worth a look: 
        - https://python-code.dev/articles/414760640
        - https://python-code.dev/articles/413164220
        - https://stackoverflow.com/questions/55322434/how-to-clear-cuda-memory-in-pytorch

- Our current software processes therapy sessions locally, whether by CPU or by GPU. Processing by CPU is incredibly slow, while processing by GPU is much faster comparatively (by at least one order of magnitude, but still far from sufficient for any manner of real-time feedback). However, this makes the software less accessible for users with not high enough hardware performance on their computers. One possible alternative to consider is to have the software's backend run on GPU cloud computing nodes, but this will require addressing privacy concerns from therapists, such as using encrypted transmission of data between frontend and backend, and timed deleting of sensitive data on the cloud, etc.

## UI & Frontend

- Support for multiple accounts for multiple therapists, and a more robust patient profiling system. This is necessary for the frontend to support therapy sessions with multiple therapists or patients or both, since by doing so, when documenting a new therapy session, we can simply select or tag all the therapists and patients that were present.

- It is necessary to add long-term tracking features for more metrics, and perhaps the ability to export those data into a file for documenting official medical records.

- UI/UX improvements to make the software more professional would be nice.
