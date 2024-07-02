
import torch

from .gaze360.model import GazeLSTM


def preprocess_video(file_path: str, gaze360_model_path: str):
    """
    Preprocesses a given video into gaze direction data (& more) for
    metric extrapolation.
    """
    model = GazeLSTM()

    if torch.cuda.is_available():
        model = torch.nn.DataParallel(model).cuda()
        checkpoint = torch.load(gaze360_model_path)
    else:
        model = torch.nn.DataParallel(model).cpu()
        checkpoint = torch.load(gaze360_model_path, map_location='cpu')
    # model.cuda() or model.cpu() can be printed for debugging purposes btw
    # (Also note that in Python, an if-else block does not create a new scope.)

    model.load_state_dict(checkpoint['state_dict'])
    # print(model.eval())

    # TODO: Input post-processed data from DensePose into the model to obtain
    # gaze directions / vectors for each person in each relevant frame.
    pass
