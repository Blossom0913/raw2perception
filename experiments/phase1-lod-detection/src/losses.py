"""
Detection losses for Phase 1 pilot: FCOS-style assignment + focal (cls) + GIoU (reg).
"""

import torch
import torch.nn.functional as F


def fcos_assign(feat_h, feat_w, stride, boxes_list, device):
    """Assign GT boxes to feature-map locations.

    Location (i, j) center = ((j + 0.5) * stride, (i + 0.5) * stride).
    A location is assigned to the SMALLEST-area GT box containing it.
    Returns per-image tensors:
        labels [N] long (num_classes for background; cls idx otherwise)
        ltrb_targets [N, 4] float (left, top, right, bottom in pixels)
        pos_mask [N] bool
    """
    num_loc = feat_h * feat_w
    ys = (torch.arange(feat_h, device=device, dtype=torch.float32) + 0.5) * stride
    xs = (torch.arange(feat_w, device=device, dtype=torch.float32) + 0.5) * stride
    cy, cx = torch.meshgrid(ys, xs, indexing="ij")
    cx = cx.reshape(-1)  # [N]
    cy = cy.reshape(-1)

    boxes = boxes_list.to(device)  # [M, 5] (cls, xmin, ymin, xmax, ymax)
    labels = torch.full((num_loc,), -1, dtype=torch.long, device=device)
    ltrb_targets = torch.zeros((num_loc, 4), dtype=torch.float32, device=device)
    if boxes.numel() == 0:
        return labels, ltrb_targets

    areas = (boxes[:, 3] - boxes[:, 1]) * (boxes[:, 4] - boxes[:, 2])
    order = torch.argsort(areas)  # smallest first; later (larger) boxes never
    # overwrite earlier (smaller) assignments

    for k in order.tolist():
        cls, xmin, ymin, xmax, ymax = boxes[k].tolist()
        inside = (cx >= xmin) & (cx < xmax) & (cy >= ymin) & (cy < ymax)
        if inside.any():
            idx = torch.nonzero(inside, as_tuple=True)[0]
            ltrb_targets[idx, 0] = cx[idx] - xmin
            ltrb_targets[idx, 1] = cy[idx] - ymin
            ltrb_targets[idx, 2] = xmax - cx[idx]
            ltrb_targets[idx, 3] = ymax - cy[idx]
            labels[idx] = int(cls)
    return labels, ltrb_targets


def focal_loss(cls_logits, labels, num_classes, alpha=0.25, gamma=2.0):
    """Sigmoid focal loss over all locations.
    cls_logits: [N, C]; labels: [N] (-1 ignored / cls idx 0..C-1 for pos;
    num_classes for background)."""
    N, C = cls_logits.shape
    bg_label = num_classes
    valid = labels >= 0
    # One-hot target: pos -> class one-hot, neg -> all zeros
    target = torch.zeros_like(cls_logits)
    pos = (labels >= 0) & (labels < num_classes)
    if pos.any():
        target[pos] = F.one_hot(labels[pos], num_classes).float()

    p = torch.sigmoid(cls_logits)
    ce = F.binary_cross_entropy_with_logits(cls_logits, target, reduction="none")
    p_t = p * target + (1 - p) * (1 - target)
    alpha_t = alpha * target + (1 - alpha) * (1 - target)
    loss = alpha_t * (1 - p_t) ** gamma * ce

    loss = loss[valid]
    num_pos = max(1, int(pos.sum().item()))
    return loss.sum() / num_pos


def giou_loss(pred_boxes, target_boxes):
    """GIoU loss between aligned xyxy boxes. pred/target: [N, 4]."""
    if pred_boxes.numel() == 0:
        return pred_boxes.sum() * 0.0
    # Clamp to image bounds handled by caller; boxes may be degenerate
    px1, py1, px2, py2 = pred_boxes.unbind(-1)
    tx1, ty1, tx2, ty2 = target_boxes.unbind(-1)

    pred_area = (px2 - px1).clamp(min=0) * (py2 - py1).clamp(min=0)
    tgt_area = (tx2 - tx1).clamp(min=0) * (ty2 - ty1).clamp(min=0)

    ix1 = torch.maximum(px1, tx1)
    iy1 = torch.maximum(py1, ty1)
    ix2 = torch.minimum(px2, tx2)
    iy2 = torch.minimum(py2, ty2)
    inter = (ix2 - ix1).clamp(min=0) * (iy2 - iy1).clamp(min=0)
    union = pred_area + tgt_area - inter + 1e-7
    iou = inter / union

    cx1 = torch.minimum(px1, tx1)
    cy1 = torch.minimum(py1, ty1)
    cx2 = torch.maximum(px2, tx2)
    cy2 = torch.maximum(py2, ty2)
    cw = (cx2 - cx1).clamp(min=0)
    ch = (cy2 - cy1).clamp(min=0)
    c_area = cw * ch + 1e-7
    giou = iou - (c_area - union) / c_area
    return (1 - giou).mean()


def decode_ltrb(ltrb, stride, feat_h, feat_w):
    """Decode per-location ltrb predictions to xyxy boxes.
    ltrb: [N, 4] or [B, N, 4] for flattened (H*W) locations."""
    device = ltrb.device
    ys = (torch.arange(feat_h, device=device, dtype=torch.float32) + 0.5) * stride
    xs = (torch.arange(feat_w, device=device, dtype=torch.float32) + 0.5) * stride
    cy, cx = torch.meshgrid(ys, xs, indexing="ij")
    cx = cx.reshape(-1)
    cy = cy.reshape(-1)
    if ltrb.dim() == 3:
        cx = cx.unsqueeze(0).expand_as(ltrb[..., 0])
        cy = cy.unsqueeze(0).expand_as(ltrb[..., 1])
    l = ltrb[..., 0]
    t = ltrb[..., 1]
    r = ltrb[..., 2]
    b = ltrb[..., 3]
    x1 = cx - l
    y1 = cy - t
    x2 = cx + r
    y2 = cy + b
    return torch.stack([x1, y1, x2, y2], dim=-1)
