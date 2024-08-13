"""
File containing classes for the window that allows for creating a new session.
"""

import shelve
import tempfile
from datetime import timedelta
from pathlib import Path
from ffmpeg import FFmpeg

from PyQt6.QtWidgets import QDialog, QDialogButtonBox, QVBoxLayout, QMessageBox
from PyQt6.QtWidgets import QDialogButtonBox as BBox

from model.session import Session
from model.patient import Patient
from gui.session.form import SessionFormLayout

import metric_collection.language.preprocessing as lpp
import metric_collection.behavior.preprocessing as bpp

from metric_collection.language.metrics import *
from metric_collection.behavior.metrics_2 import *


class NewSession(QDialog):
    """Dialog window that creates a new session."""

    def __init__(self, patient: Patient, parent=None):
        super().__init__(parent)
        self.patient = patient  # patient that we're dealing with

        self.setWindowTitle('New Session')

        # Buttons in the dialog:
        buttons = (
            BBox.StandardButton.Save | BBox.StandardButton.Cancel
        )
        self.button_box = QDialogButtonBox(buttons)
        self.button_box.accepted.connect(self.create_session)
        self.button_box.rejected.connect(self.reject)
        self.button_box.setCenterButtons(True)

        # The form in the dialog:
        self.session_form = SessionFormLayout()

        layout = QVBoxLayout()
        layout.addLayout(self.session_form)
        layout.addWidget(self.button_box)

        self.setLayout(layout)

    def create_session(self):
        # Custom function for saving the new patient into DB before exiting.
        valid, err_messages = self.session_form.validate_fields()

        if not valid:
            QMessageBox.warning(
                self,
                'Some fields entered are invalid!',
                "\n".join(err_messages),
                buttons=QMessageBox.StandardButton.Ok,
                defaultButton=QMessageBox.StandardButton.Ok
            )
        else:
            # Process Audio:
            with tempfile.TemporaryDirectory() as tempdir_name:
                audio_file = Path(tempdir_name) / 'temp_vtoa.wav'
                therapist_input = Path(tempdir_name) / 'temp_therapist.wav'

                ffmpeg = (
                    FFmpeg()
                    .option('y')
                    .input(self.session_form.get_file_path())
                    .output(audio_file)
                )
                ffmpeg.execute()

                ffmpeg2 = (
                    FFmpeg()
                    .option('y')
                    .input(self.session_form.get_therapist_file_path())
                    .output(therapist_input)
                )
                ffmpeg2.execute()

                audio_p_res = lpp.preprocess_recording(
                    str(audio_file),
                    [str(therapist_input)],
                    2  # WARNING: VALUE MUST BE IN FORM AS INPUT
                )

            # Process Video:
            v_meta, video_p_res = bpp.preprocess_video(
                self.session_form.get_file_path(),
                True  # WARNING: VALUE NEEDS TO BE ABLE TO BE CONFIGURED
            )

            # Store:
            with shelve.open('database') as db:
                patients = db['patients']
                for i, patient in enumerate(patients):
                    if patient.uuid == self.patient.uuid:
                        patients[i].sessions.append(
                            # WARNING: BELOW NEEDS TO BE MORE ROBUST
                            Session(
                                self.session_form.get_session_date(),
                                timedelta(seconds=audio_p_res['session_time']),

                                m_language_complexity(audio_p_res).items()[0],
                                m_response_latencies(audio_p_res).items()[0],
                                m_response_frequency(auido_p_res).items()[0],
                                m_response_rate(audio_p_res).items()[0],
                                m_response_duration(audio_p_res).items()[0],
                                m_response_duration_per_hour(
                                    audio_p_res
                                ).items()[0],

                                m_mutual_attention_span(
                                    v_meta, v_meta,
                                    video_p_res, video_p_res,
                                ),
                                m_mutual_attention_rate(
                                    v_meta, v_meta,
                                    video_p_res, video_p_res,
                                ),
                                m_joint_attention_span(
                                    v_meta, v_meta,
                                    video_p_res, video_p_res
                                ),
                                m_joint_attention_rate(
                                    v_meta, v_meta,
                                    video_p_res, video_p_res
                                )
                            )
                        )

                db['patients'] = patients

            self.accept()
