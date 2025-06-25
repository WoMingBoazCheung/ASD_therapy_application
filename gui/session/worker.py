"""
File that contains classes for processing a recording of a therapy session,
and its relevant signals to emit upon certain checkpoints.
"""

import shelve
import tempfile
from datetime import date, timedelta
from pathlib import Path
from ffmpeg import FFmpeg

from PyQt6.QtCore import QObject, pyqtSignal, QRunnable, pyqtSlot

from model.session import Session

import metric_collection.language.preprocessing as lpp
import metric_collection.behavior.preprocessing as bpp

import metric_collection.language.metrics_one as lmetrics  # assuming 1-to-1
import metric_collection.behavior.metrics_2 as bmetrics

# List of language metric functions, which take the same parameter, thus easier
# to run all at the same time via iteration:
L_METRICS = [
    lmetrics.m_language_complexity,
    lmetrics.m_response_latencies,
    lmetrics.m_response_frequency,
    lmetrics.m_response_rate,
    lmetrics.m_response_duration,
    lmetrics.m_response_duration_per_hour,
]

# Similarly, list of behavioral metric functions:
B_METRICS = [
    bmetrics.m_mutual_attention_span,
    bmetrics.m_mutual_attention_rate,
    bmetrics.m_joint_attention_span,
    bmetrics.m_joint_attention_rate,
]


class WorkerSignals(QObject):
    """
    Class that defines all the signals that might emit from the worker thread.
    """

    work_started = pyqtSignal()   # triggers UI to open process dialog box
    work_finished = pyqtSignal()  # triggers UI to close dialog box & refresh

    # For updating the progress bar:
    # receiver function takes an integer, and a string as a message for the
    # progress bar
    progress_update = pyqtSignal(int, str)

    # For when there's an error during processing, returns error object:
    # triggers UI close the progress dialog AND open another dialog box
    # that reports the error
    error_occurred = pyqtSignal(object)


class Worker(QRunnable):
    """
    Class that enables running the processing step of a therapy recording
    asynchronously in a separate thread.
    """

    def __init__(self, patient_uuid: str, session_date: date,
                 file_path: str, file_path_2: str, therapist_input_path: str,
                 use_alt_algo: bool):
        super().__init__()

        self.patient_uuid = patient_uuid

        self.session_date = session_date
        self.file_path = file_path
        self.file_path_2 = file_path_2  # recording from a different angle
        self.therapist_input_path = therapist_input_path
        self.use_alt_algo = use_alt_algo

        self.signals = WorkerSignals()

    @pyqtSlot()  # (decorator that makes the function able to be slotted)
    def run(self):
        """
        Processing of a therapy recording.
        """
        try:
            self.signals.work_started.emit()
            self.signals.progress_update.emit(0, 'Converting Input Files.')

            audio_res = None
            v_meta = v_meta_2 = None
            video_res = video_res_2 = None

            print(f"Session file path: {self.file_path}")

            # Process Audio if both main file and therapist input are provided
            if self.file_path and self.therapist_input_path:
                with tempfile.TemporaryDirectory() as tempdir_name:
                    audio_file = Path(tempdir_name) / 'temp_vtoa.wav'
                    therapist_input = Path(tempdir_name) / 'temp_therapist.wav'

                    ffmpeg = (
                        FFmpeg()
                        .option('y')
                        .input(self.file_path)
                        .output(audio_file)
                    )
                    ffmpeg.execute()

                    ffmpeg2 = (
                        FFmpeg()
                        .option('y')
                        .input(self.therapist_input_path)
                        .output(therapist_input)
                    )
                    ffmpeg2.execute()

                    self.signals.progress_update.emit(20, 'Processing Audio.')

                    audio_res = lpp.preprocess_recording(
                        str(audio_file),
                        [str(therapist_input)],
                        2  # "hyperparameter" because of the frontend at this stage
                    )
            else:
                self.signals.progress_update.emit(20, 'Skipping Audio Processing.')

            # Process Video if main file is provided
            if self.file_path:
                self.signals.progress_update.emit(50, 'Processing Video.')
                v_meta, video_res = bpp.preprocess_video(
                    self.file_path,
                    self.use_alt_algo,
                )
            else:
                self.signals.progress_update.emit(50, 'Skipping Video Processing.')

            # Process Video from different angle if provided and different from main file
            if self.file_path_2 and self.file_path_2 != self.file_path:
                self.signals.progress_update.emit(80, 'Processing Second Video.')
                v_meta_2, video_res_2 = bpp.preprocess_video(
                    self.file_path_2,
                    self.use_alt_algo,
                )
            else:
                v_meta_2 = v_meta
                video_res_2 = video_res
                self.signals.progress_update.emit(80, 'Skipping Second Video Processing.')

            self.signals.progress_update.emit(90, 'Storing Data.')

            # Store Results in DB:
            with shelve.open('database') as db:
                patients = db['patients']

                for i, patient in enumerate(patients):
                    if patient.uuid != self.patient_uuid:
                        continue

                    # Fill in values or defaults for Session fields
                    session_duration = timedelta(seconds=v_meta['running_time_sec']) if v_meta else timedelta(0)
                    audio_data = audio_res if audio_res else {}
                    lang_metrics = [fn(audio_res) if audio_res else None for fn in L_METRICS]
                    lang_complexity = lang_metrics[0] if lang_metrics[0] is not None else 0
                    response_latencies = lang_metrics[1] if lang_metrics[1] is not None else []
                    response_frequency = lang_metrics[2] if lang_metrics[2] is not None else 0
                    response_rate = lang_metrics[3] if lang_metrics[3] is not None else 0.0
                    response_duration = lang_metrics[4] if lang_metrics[4] is not None else 0.0
                    response_duration_per_hour = lang_metrics[5] if lang_metrics[5] is not None else 0.0

                    behav_metrics = [
                        fn(v_meta, v_meta_2, video_res, video_res_2)
                        if v_meta and v_meta_2 and video_res and video_res_2 else None
                        for fn in B_METRICS
                    ]
                    mutual_attention_span = behav_metrics[0] if behav_metrics[0] is not None else 0.0
                    mutual_attention_rate = behav_metrics[1] if behav_metrics[1] is not None else 0.0
                    joint_attention_span = behav_metrics[2] if behav_metrics[2] is not None else 0.0
                    joint_attention_rate = behav_metrics[3] if behav_metrics[3] is not None else 0.0

                    patients[i].sessions.append(
                        Session(
                            self.session_date,
                            session_duration,
                            audio_data,
                            lang_complexity,
                            response_latencies,
                            response_frequency,
                            response_rate,
                            response_duration,
                            response_duration_per_hour,
                            mutual_attention_span,
                            mutual_attention_rate,
                            joint_attention_span,
                            joint_attention_rate,
                        )
                    )
                    break

                db['patients'] = patients

            self.signals.progress_update.emit(100, 'Done!')

        except Exception as e:
            self.signals.error_occurred.emit(e)
        else:
            self.signals.work_finished.emit()
