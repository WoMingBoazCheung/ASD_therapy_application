# AI Assisted ASD Therapy Enhancement App

## Project Setup

### Note on Git LFS

This project uses Git Large File Storage (Git FLS) to store large AI models.

Please ensure that you have Git LFS installed before cloning the project. 

Make sure to run `git lfs pull` after the project is cloned to pull the LFS objects.

Details can be found at: `https://git-lfs.com`.

### Virtual Environment Setup 

This project uses a Python Virtual Environment (through `virtualenv`) with Python version 3.12.3.

To set up the virtual environment, run `virtualenv venv` in the root directory of the project with the virtualenv package installed via pip3 (make sure to check that the Python version is >= 3.12.3).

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


### Installing OpenPose

The movement metrics collection part of the project depends on the OpenPose Python API (pyopenpose). To use it, you need to build OpenPose from source on your computer with the BUILD_PYTHON=ON option enabled.

1. Prerequisites

    - **Git**
    - **CMake** (≥ 3.12)
    - **OpenCV** (≥ 3.0)
    - **C++ compiler**  
    - GCC/Clang on Linux/macOS  
    - Visual Studio (2019 or later) on Windows
    - **Python** (3.8+ recommended)
    - **(Optional)** CUDA + cuDNN if you want GPU acceleration

2. Clone OpenPose

    ```bash
    git clone https://github.com/CMU-Perceptual-Computing-Lab/openpose.git
    cd openpose
    git submodule update --init --recursive --remote
    ```

3. Configure with CMake

    Create a build directory and configure OpenPose with Python support:

    ```
    mkdir build
    cd build
    cmake .. -DBUILD_PYTHON=ON -DBUILD_EXAMPLES=OFF
    ```

4. Build

    Linux/macOS:
    ```
    make -j`nproc`
    ```

    Windows:
    Open OpenPose.sln in Visual Studio
    Set configuration to Release
    Build the solution

5. Locate the Python Module

    After building, you’ll find pyopenpose in:

    Linux/macOS:
    ```
    build/python/openpose/pyopenpose.cpython-<ver>-x86_64-linux-gnu.so
    ```

    Windows:
    ```
    build/python/openpose/Release/pyopenpose.pyd
    ```

6. Copy that module into your venv path

    Linux/macOS:
    ```
    cp build/python/openpose/pyopenpose.cpython-312-x86_64-linux-gnu.so \
    /Users/asd_therapy_project/venv/lib/python3.12/site-packages/pyopenpose.so
    ```

    Windows:
    ```
    Copy-Item build\python\openpose\Release\pyopenpose.pyd `
        -Destination .\venv\Lib\site-packages\pyopenpose.pyd
    ```

    For more help refer to the [offical documentation](https://github.com/CMU-Perceptual-Computing-Lab/openpose/blob/master/doc/installation/0_index.md) for installing openpose



## Running the Project

To run the project in development mode, simply run `python3 main.py` or `python main.py` after activating the virtual environment.

**IMPORTANT NOTE**: If on MacOS, and the Whisper-Timestamped library fails to run because of SSL-related issues, then a fix can be performed by running the `ssl_fix.command` shell script in the project's root directory, **after activating the virtual environment**. This only needs to be done once.

## Helpful Materials

### Notable Dependencies

- virtualenv

- pyannote.audio (https://github.com/pyannote/pyannote-audio?tab=readme-ov-file)
- whisper_timestamped (https://github.com/linto-ai/whisper-timestamped?tab=readme-ov-file#example-output)
- pydub (https://github.com/jiaaro/pydub)

- OpenPose (https://github.com/CMU-Perceptual-Computing-Lab/openpose)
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


