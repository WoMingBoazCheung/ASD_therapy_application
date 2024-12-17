# Diarization Testing and Analysis

## Motivation
- The initial diarization model used (Pyannote-Audio) offers poor accuracy for child-adult diarization 
    - This is because the model is meant for general diarization, differentiating between usually adult speakers
    - The model was likely trained and tested on mostly adult voices
- The initial diarization model actually gives too much information, it can tell apart different adult speakers; we only care about if the speaker is an adult or a child
- The initial diarization model is slow (takes a few minutes to diarize a five-minute audio clip).
- A recent paper targeting child-adult speech diarization creates a new model which targets this very [situation](https://arxiv.org/abs/2409.08881). 

## Custom diarization algorithm motivation
- We test the diarization models on a set of files: [ASDBank AAC Minimally Speaking Autism Corpus](https://asd.talkbank.org/access/English/AAC.html)
- We test accuracy: the total number of correct predictions over the total amount of diarizations
  - From results, we see that the diarization accuracies of both the Pyannote model and the paper's model are similar. This is likely due to the silences in the audio files overpowering the accuracy, as often times, in audio files, there is more silence than speech.
- We test accuracy without counting silences in the accuracy calculation.
  - We see a large difference in accuracy between the pyannote model and the paper's model for a majority of the files (paper does better).
- A cheap way of increasing the accuracy of predicting the speaker during non-silent intervals is to make the prediction never predict silences, and only predict child or adult
  - This does increase the accuracy significantly from experimentation, but during non-silence intervals the accuracy becomes poor
  - Idea: get accurate silence detection and combine it with this diarization to get an increase in accuracy during non-silence intervals while maintaining the accuracy overall.
## Custom diarization algorithm
- Run the audio through the paper's model; this gives us a set of diarization intervals
- Extend these diarization intervals to get a set of diarization intervals without silences between the intervals
- Run the audio through a deep neural network to remove the non-vocals
- Threshold the audio and generate a set of diarization intervals which indicates when a person is speaking, and when is not
- Intersect the first set of diarization intervals (created from running the audio through the model) with the set of speaking intervals from the deep neural network to get a final set of intervals which represent the diarization
## Results
- Shows a significant increase in diarization accuracy during non-silent intervals while maintaining overall accuracy
- However, has a decrease in silence detection accuracy
## Future Work
- Further validate findings and fine tune models
- Look into other voice activity detection methods in order to improve silence detection of the model; this might lead to greater accuracy of the model in general
- Look into data synthesization techniques, such as the one mentioned in [(Paper)](xu2024dataefficientchildadultspeaker), in order to generate data which can be used for further fine tuning child-adult diarization models.
## Other changes to the software
- Implemented a wrapper for a diarization model found in a paper for child-adult diariziaton
- Created modified versions of the diarization model in the paper 
  - One of them uses a voice activity detection model for silence detection, while the other just uses thresholding and noise filtering techniques
- Implemented a constant in the language module which determines if the algorithm uses the pyannote model or the thresholding paper model
- Changed the way word transcriptions are created
  - Before, it simply picked the speaker who's diarization was not disjoint from the word, now does a calculation to see the "majority speaker" during a word
- Fixed bugs with CUDA memory