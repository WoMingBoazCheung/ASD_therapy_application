import os
import numpy as np
import pyopenpose as op

def run_test():
    """
    A simple test to verify that the OpenPose Python bindings are installed
    and configured correctly.
    """
    opWrapper = None
    try:
        print("--- OpenPose Python Binding Test ---")

        # 1. Set up OpenPose parameters
        params = {
            "model_folder": os.path.expanduser("~/openpose-with-caffe-for-MacM1/models"),
            "face": False,  # Disabled for a quicker test
            "hand": False,  # Disabled for a quicker test
            "render_pose": 0,
            "display": 0,
        }
        print(f"Using model folder: {params['model_folder']}")

        # 2. Initialize OpenPose
        print("Initializing OpenPose wrapper...")
        opWrapper = op.WrapperPython()
        opWrapper.configure(params)
        opWrapper.start()
        print("OpenPose wrapper started successfully.")

        # 3. Create a dummy image (a black square)
        print("Creating a dummy image for processing...")
        dummy_image = np.zeros((480, 640, 3), dtype=np.uint8)

        # 4. Process the image
        datum = op.Datum()
        datum.cvInputData = dummy_image
        opWrapper.emplaceAndPop(op.VectorDatum([datum]))

        # 5. Check the results
        print("\n--- Test Results ---")
        # For a blank image, we don't expect to find keypoints.
        # The main goal is to ensure the script runs without crashing.
        if datum.poseKeypoints is not None:
            print(f"✅ Success! OpenPose processed the image and found {datum.poseKeypoints.shape[0]} person(s).")
        else:
            print("✅ Success! OpenPose processed the image without errors, but found no keypoints (as expected for a blank image).")

        print("\nThe installation appears to be working correctly.")

    except ImportError:
        print("\n❌ ERROR: Failed to import 'pyopenpose'.")
        print("Please ensure that the OpenPose Python bindings are correctly installed and that the library is in your PYTHONPATH.")
    except Exception as e:
        print(f"\n❌ An unexpected error occurred: {e}")
        print("Please double-check your OpenPose installation, model paths, and ensure all dependencies are correct.")
    finally:
        if opWrapper is not None:
            print("Shutting down OpenPose wrapper.")
            opWrapper.stop()

if __name__ == "__main__":
    run_test()
