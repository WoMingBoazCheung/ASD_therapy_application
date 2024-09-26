"""
File for postprocessing the raw output data from DensePose into bounding boxes.
"""

import numpy as np
from pathlib import Path


def process_densepose_result(data: list[dict], file_name_digits: int) -> dict:
    """
    Processes the result from DensePose, after it's been applied to a video
    (more specifically a video's frames).

    @param data : the results returned by the densepose_apply_net function
                  in the densepose_apply_net module
    @param file_name_digits : the total number of numerical digits used for
                              indexing the frames, needed for the first step
    @return the postprocessed result, which contains, for each frame that
            contains at least a person, the persons' IDs mapped to their
            heads' bounding boxes, and their eye positions.
    """
    # First extract all the bounding boxes of all the heads in the video.
    names = np.array(
        [int(Path(frame['file_name']).stem[-file_name_digits:]) - 1
            for frame in data],
        object
    )
    bboxes = np.array([extract_heads_bbox(frame) for frame in data], object)
    final_results = {n: b for n, b in zip(names, bboxes) if len(bboxes) > 0}

    # Then give each person in the video an ID, assign them to head boxes,
    # and keep track of them for each frame.
    id_num = 0
    tracking_id = dict()
    identity_last = dict()
    frames_with_people = list(final_results.keys())

    frames_with_people.sort()

    for i in frames_with_people:
        speople = final_results[i]
        identity_next = dict()

        for j in range(len(speople)):
            bbox_head = speople[j][0]
            bbox_body = speople[j][1]

            if bbox_head is None:
                continue

            id_val = find_id(bbox_head, identity_last)
            if id_val is None:
                id_num += 1
                id_val = id_num

            # Future work: Improve eye location
            eyes = [(bbox_head[0] + bbox_head[2]) / 2.0,
                    (0.65 * bbox_head[1] + 0.35 * bbox_head[3])]
            identity_next[id_val] = (bbox_head, eyes, bbox_body)

        identity_last = identity_next
        tracking_id[i] = identity_last

    # By this point tracking_id contains, for each and every frame, a person's
    # ID mapped to their bounding box.
    return tracking_id


def extract_heads_bbox(frame):
    """
    Helper function to process_densepose_result.
    Extracts the head bounding boxes (bboxes) and body bounding boxes
    (body_bboxes) of the heads in a video frame.
    """
    if 'pred_densepose' not in frame:
        return []
    N = len(frame['pred_densepose'])
    if N == 0:
        return []

    bbox_list = []
    for i in range(N - 1, -1, -1):  # [N-1 -> 0]
        dp_record = frame['pred_densepose'][i]
        body_bbox = frame['pred_boxes_XYXY'][i].cpu().numpy()
        bbox = get_head_bbox(body_bbox, dp_record)

        if bbox is None:
            continue

        bbox_list.append(
            (bbox, body_bbox)
        )

    return bbox_list


def find_id(bbox, id_dict):
    """
    Helper function to process_densepose_result.
    Assigns person IDs to bounding boxes.
    """
    id_final = None
    max_iou = 0.5

    for k in id_dict.keys():
        if compute_iou(bbox, id_dict[k][0]) > max_iou:
            id_final = k
            max_iou = compute_iou(bbox, id_dict[k][0])

    return id_final


def get_head_bbox(body_bbox, dense_pose_record):
    """
    Helper function to extract_heads_bbox.
    Computes the tight bounding box of a binary mask.
    """
    # Code from Detectron modifyied to make the box 30% bigger

    labels = dense_pose_record

    mask = (labels == 23) | (labels == 24)

    if not np.any(mask):
        return None

    xs = np.where(np.sum(mask, axis=0) > 0)[0]
    ys = np.where(np.sum(mask, axis=1) > 0)[0]

    # W = labels.shape[0]
    # H = labels.shape[1]

    if len(xs) == 0 or len(ys) == 0:
        return None

    x0 = xs[0]
    x1 = xs[-1]

    y0 = ys[0]
    y1 = ys[-1]

    w = x1 - x0
    h = y1 - y0

    x0 = max(0, x0 - w * 0.15)
    x1 = max(0, x1 + w * 0.15)
    y0 = max(0, y0 - h * 0.15)
    y1 = max(0, y1 + h * 0.15)

    x0 += body_bbox[0]
    x1 += body_bbox[0]
    y0 += body_bbox[1]
    y1 += body_bbox[1]

    return np.array((x0, y0, x1, y1), dtype=np.float32)


def compute_iou(bb1, bb2):
    """
    Helper function to find_id.
    Helps keep track of the same person when their bounding boxes intersect.
    """
    # determine the coordinates of the intersection rectangle
    x_left = max(bb1[0], bb2[0])
    y_top = max(bb1[1], bb2[1])
    x_right = min(bb1[2], bb2[2])
    y_bottom = min(bb1[3], bb2[3])

    if x_right < x_left or y_bottom < y_top:
        return 0.0

    # The intersection of two axis-aligned bounding boxes is always an
    # axis-aligned bounding box
    intersection_area = (x_right - x_left) * (y_bottom - y_top)

    # compute the area of both AABBs
    bb1_area = (bb1[2]-bb1[0]) * (bb1[3]-bb1[1])
    bb2_area = (bb2[2]-bb2[0]) * (bb2[3]-bb2[1])

    # compute the intersection over union by taking the intersection
    # area and dividing it by the sum of prediction + ground-truth
    # areas - the interesection area
    iou = intersection_area / float(bb1_area + bb2_area - intersection_area)
    eps = 1e-8

    if iou <= 0.0 or iou > 1.0 + eps:
        return 0.0

    return iou
