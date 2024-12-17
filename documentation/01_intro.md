# Intro

## Current Phase Overview & Goals

The main goal of the current phase of the project (phase one) is to primarily assist therapists in gathering (quantifiable) metrics and data throughout an ASD therapy session, so that data collection is done by the software / AI agent instead of the therapist, and thus the therapist can focus entirely on the therapy itself.

More specifically:
- The software is able to collect a series of language-related metrics.
- The software is able to collect a series of behavior-related metrics.
- The software is able to obtain quantifiable results based on those metrics, and present those results.
- The software is able to track and present the progress of a patient throughout their treatment.

## Metrics Implemented

### Language Metrics

- Language Complexity: (aka. Cumulative Unique Words) the total number of unique words that the patient used throughout a therapy session, can be used to derive Language Age, which has a direct relationship with this metric.
    - If we keep track of the set of unique words that a patient has utilized throughout multiple therapy sessions, we can keep track of a patient's vocabulary growth over time. (future work)

- Response Frequency: total number of verbal responses that a patient made during a session.

- Response Rate: total number of verbal responses that a patient made per unit time.
    - If we are able to obtain the total number of prompts initiated by the therapists during a session, we can use it in conjunction with the Response Frequency to obtain the percentage of times the patient responds to a prompt (aka. Social Responsiveness). (future work)

- Response Latency: (aka. Inter-response Time) the delay between a therapist's prompt and the patient's response, if the patient responds.

- Response Duration: the total time the patient spends 
    - From this we can obtain the Response Duration per unit time, which can indicate the patient's verbal aptitude.

### Behavioral Metrics

- Mutual Attention Span: total amount of time the therapist and the patient spent looking at / paying attention to each other.

- Mutual Attention Rate: Mutual Attention Span per unit time, useful for tracking long-term progress.

- Joint Attention Span: total amount of time the therapist and the patient spent looking at / paying attention to the same thing.

- Joint Attention Rate: Joint Attention Span per unit time, useful for tracking long-term progress.

## Extra Metrics Identified (Not Implemented Yet)

- Complexity of Play: complexity of the patient's bodily movements during play therapy, requires identifying and mapping the locations of patients' limbs.

- Number of Repetitive Behavioral Patterns

- (See future work section for details on more metrics.)

## Quick links

### [Libraries and Technologies Used](02_libraries_and_technologies.md)

### [Architecture of the Project](03_architecture.md)

### [User Manual](04_user_manual.md)

### [Future Work](05_future_work.md)

### [Diarization Tests](06_diarization_tests.md)