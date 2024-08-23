# User Manual

## Intro & Starup

There are 2 ways of starting up the project:

- To start up the app from source (i.e. in development mode), simply follow the instructions in README to activate a virtual environment, and ensure that you have all the dependencies installed within the virtual environment. Afterwards, simply type `python3 main.py` while in the project's root directory to start up the project.

- If you are starting up the app from a standalone executable from one of our release versions, then simply open the executable.

## Dashboard

Upon opening the app, you will see the dashboard, like so:

![App Dashboard](assets/guide_dashboard.png)

## Adding a Patient

Clicking on the "**Add New Patient**" button on the sidebar will open a form like this:

![New Patient Form](assets/guide_new_patient.png)

After filling the form, click on "**Save**" to create a new patient. The new patient should automatically show up in the list of patients in the sidebar.

Say for example, we would like to create a patient like so:

![New Patient Example](assets/guide_new_patient_example.png)

Then after clicking on "**Save**", the form will close, and the new patient's alias will show up as an entry in the list of patients, like so:

![New Patient Example After](assets/guide_new_patient_example_after.png)

## Viewing, Editing a Patient's Info

To view a patient, simply click on the patient's alias in the list of patients on the sidebar. The Overview section to the right of the sidebar should update to display the information of the patient that you have chosen.

![View Patient Example](assets/guide_view_patient_example.png)

To edit the information of a patient or to delete a patient, simply click on the "**Edit Patient Details**" button, a form will pop up like so:

![Edit Patient Example](assets/guide_edit_patient_example.png)

This form allows you to edit the information of a patient (where changes will take place after clicking "**Save**"), and it allows you to delete a patient (along with all of the data) by clicking on the "**DELETE**" button.

## Submitting a New Session for a Patient

In order to submit a new session for a patient, simply click on the "**Submit a New Session**" button in a patient's overview screen, then a form like so will pop up:

![New Session](assets/guide_new_session.png)

For now, the form will ask for:
- On which day did the session take place;
- The video recording of the therapy session from at least 2 different camera angles (that must not be directly opposite each other); **this is required** to guarantee the correctness and accuracy of our algorithm;
- A voice sample of the therapist that participated in this therapy session, either as a video or an audio clip (of no more than 5 seconds is recommended); **this is required** so that our algorithm can distinguish between the voices of therapists and the voice of patients in the session;
- The algorithm that you prefer when processing the session recording; **checking the box selects the latest algorithm, which is recommended**.

After clicking "**Save**", a window with a progress bar should open, and the app will start processing your session recording. This process may take a long time, so please be patient.

After the processing is completed, the window with the progress bar will close, and the patient's list of sessions will have automatically updated to show the new session.

## Viewing the Metrics for a Session

To view the metrics that the app extrapolated from a therapy session, simply **double click** on a session listed in a patient's session list.

Say we have a patient like so:

![Sessions of Patient](assets/guide_sessions_of_patient.png)

We can double click on a session, and this will open up a window, in which contains not only the metrics gathered, but also a visualized timeline of verbal communications between the therapist and the patient, like so:

![View Session](assets/guide_view_session.png)

## Viewing Progress of a Patient

To view the progess of a patient in a certain metric over time (over a series of therapy sessions), simply click on the "**Progress**" button in a patient's overview, this will open a drop down menu of all the metrics that are currently available to be graphed. By clicking on one, a free-floating window will open, containing the graph mapping the metric over the series of all therapy sessions done by the patient, like so:

![View Progress](assets/guide_view_progress.png)

Also note that a graph can only be generated when a patient has at least 2 sessions submitted and processed.

