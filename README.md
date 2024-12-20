# AI Assisted ASD Therapy Enhancement App

## Project Setup

### Note on Git LFS

This project uses Git Large File Storage (Git FLS) to store large AI models.

Please ensure that you have Git LFS installed before cloning the project. 

Make sure to run `git lfs pull` after the project is cloned to pull the LFS objects.

Details can be found at: `https://git-lfs.com`.

### Virtual Environment Setup 

This project uses a Python Virtual Environment (through `virtualenv`) with Python version 3.12.3.

Note that the virtual environment itself is NOT included in the repository, and needs to be set up locally.

To set up the virtual environment, run `virtualenv venv` in the root directory of the project (i.e. where `main.py` is; or run `virtualenv [environment_name]`, since "venv" here is just the name of the virtual environment here) with the virtualenv package installed via pip3 (make sure to check that the Python version is >= 3.12.3).
- If any issues occur with building Detectron 2 from the repo, then install its dependencies first manually by doing `pip3 install torch torchvision torchaudio wheel setuptools cython`
- You might want to download torch manually. That is, go to https://pytorch.org/, scroll to the bottom and generate the correct command to install torch for your specific computer configuration, and run said command
- There might be other build-from-repo-related issues occuring with using `requirements.txt`, if so, remove the long hash string appended to the repo links that starts with an @ symbol. 
    - For example, `git+https://github.com/facebookresearch/detectron2.git@70f454304e1a38378200459dd2dbca0f0f4a5ab4` should be changed to `git+https://github.com/facebookresearch/detectron2.git`.

To activate the virtual environment, run `source venv/bin/activate` in your terminal (or `source [environment_name]/bin/activate`; works in UNIX-based OSes only).

To deactivate the virtual environment, simply run `deactivate`.

To delete the current virtual environment (e.g. for the purposes of setting up a new one), just remove the folder containing the virutal environment ("venv" in this example).

### Dependency Installation

**IMPORTANT NOTE**: If on MacOS, make sure the run the following commands before proceeding with installing dependencies (since we are building certain libraries from source).
```
export GRPC_PYTHON_BUILD_SYSTEM_OPENSSL=1
export GRPC_PYTHON_BUILD_SYSTEM_ZLIB=1
export MACOSX_DEPLOYMENT_TARGET=[your current MacOS version, e.g. 14.3.1]
```

The app (and each package & subpackage in it) currently has its dependencies stored in requirements.txt.
To install all the dependencies in a virtual environment, simply run `pip3 install -r requirements.txt` while in the projects root directory.

## Running the Project

To run the project in development mode, simply run `python3 main.py` or `python main.py` after activating the virtual environment.

**IMPORTANT NOTE**: If on MacOS, and the Whisper-Timestamped library fails to run because of SSL-related issues, then a fix can be performed by running the `ssl_fix.command` shell script in the project's root directory, **after activating the virtual environment**. This only needs to be done once.

## Helpful Materials

### Notable Dependencies

- virtualenv

- pyannote.audio (https://github.com/pyannote/pyannote-audio?tab=readme-ov-file)
- whisper_timestamped (https://github.com/linto-ai/whisper-timestamped?tab=readme-ov-file#example-output)
- pydub (https://github.com/jiaaro/pydub)

- DensePose (sub-project within https://github.com/facebookresearch/detectron2)
    - Detectron2 (https://github.com/facebookresearch/detectron2)
    - PyTorch, Wheel, SetupTools, Cython (dependencies of the above)
- Gaze360 (https://github.com/erkil1452/gaze360)
- GazeNet by Kyoto University (https://github.com/kyotovision-public/dynamic-3d-gaze-from-afar)

- PyQt6 (https://pypi.org/project/PyQt6/)
    - For detailed documentation, go to: https://www.riverbankcomputing.com/static/Docs/PyQt6/index.html

- python-ffmpeg (https://python-ffmpeg.readthedocs.io/en/latest/)

- ffmpeg (Command line tool, needs to be installed separately; see https://ffmpeg.org)

### Extra Helpful Materials

- https://github.com/lablab-ai/Whisper-transcription_and_diarization-speaker-identification-/tree/main


