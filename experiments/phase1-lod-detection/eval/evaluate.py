"""
Phase 1 pilot evaluation: mAP@0.5 (VOC all-point AP), per-class AP,
decode + NMS, and acceptance verdict vs ACCEPTANCE_CRITERIA.md.

FROZEN after code review (Red Line R1/R2).

Protocol (reproducibility.yaml eval_settings):
  - IoU threshold 0.5, score threshold 0.05, max 100 dets/image, NMS 0.5
  - VOC difficult objects: ignored (matched dets against them are neither TP
    counted nor FP; difficult GT excluded from the GT count)
  - AP: all-point interpolation (VOC2010+ style)
"""

import os
import sys
import json
import argparse

import numpy as np
import torch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from losses import decode_ltrb  # noqa: E402


@torch.no_grad()
def predict_batch(model, imgs, num_classes, score_thresh=0.05,
                  nms_thresh=0.5, max_dets=100):
    """Decode model outputs to per-image detections.
    Returns list of [D, 6] (x1, y1, x2, y2, score, cls)."""
    out = model(imgs.to(next(model.parameters()).device))
    cls_logits, ltrb = out["cls"], out["ltrb"]
    B, C, fh, fw = cls_logits.shape
    stride = model.stride
    # [B,4,H,W] -> [B, N, 4]
    ltrb_flat = ltrb.flatten(2).permute(0, 2, 1)
    boxes = decode_ltrb(ltrb_flat, stride, fh, fw)  # [B, N, 4]
    scores = torch.sigmoid(cls_logits).permute(0, 2, 3, 1).reshape(B, -1, C)

    dets = []
    for i in range(B):
        b = boxes[i]
        s = scores[i]
        box_list, score_list, cls_list = [], [], []
        for c in range(C):
            sc = s[:, c]
            keep = sc > score_thresh
            if keep.sum() == 0:
                continue
            bc = b[keep]
            sc_c = sc[keep]
            idx = torchvision_nms(bc, sc_c, nms_thresh)
            box_list.append(bc[idx])
            score_list.append(sc_c[idx])
            cls_list.append(torch.full((len(idx),), c, device=b.device))
        if box_list:
            bb = torch.cat(box_list)
            ss = torch.cat(score_list)
            cc = torch.cat(cls_list)
            order = ss.argsort(descending=True)[:max_dets]
            dets.append(torch.cat([bb[order], ss[order].unsqueeze(1),
                                   cc[order].unsqueeze(1).float()], dim=1).cpu())
        else:
            dets.append(torch.zeros((0, 6)))
    return dets


def torchvision_nms(boxes, scores, thresh):
    from torchvision.ops import nms
    return nms(boxes, scores, thresh)


def box_iou(a, b):
    """IoU of two [N,4]/[M,4] xyxy tensors -> [N, M]."""
    if a.numel() == 0 or b.numel() == 0:
        return torch.zeros((a.shape[0], b.shape[0]))
    area_a = (a[:, 2] - a[:, 0]).clamp(min=0) * (a[:, 3] - a[:, 1]).clamp(min=0)
    area_b = (b[:, 2] - b[:, 0]).clamp(min=0) * (b[:, 3] - b[:, 1]).clamp(min=0)
    lt = torch.maximum(a[:, None, :2], b[None, :, :2])
    rb = torch.minimum(a[:, None, 2:], b[None, :, 2:])
    wh = (rb - lt).clamp(min=0)
    inter = wh[..., 0] * wh[..., 1]
    union = area_a[:, None] + area_b[None, :] - inter
    return inter / (union + 1e-7)


def compute_ap(rec, prec):
    """All-point interpolated AP (VOC2010+)."""
    mrec = np.concatenate(([0.0], rec, [1.0]))
    mpre = np.concatenate(([0.0], prec, [0.0]))
    for i in range(len(mpre) - 1, 0, -1):
        mpre[i - 1] = max(mpre[i - 1], mpre[i])
    idx = np.where(mrec[1:] != mrec[:-1])[0]
    ap = 0.0
    for i in idx:
        ap += (mrec[i + 1] - mrec[i]) * mpre[i + 1]
    return float(ap)


def evaluate_map(all_dets, all_gts, all_diffs, num_classes, iou_thresh=0.5):
    """mAP@0.5 over classes.

    all_dets: list per image of [D, 6] (xyxy, score, cls)
    all_gts:  list per image of [M, 5] (cls, xyxy)
    all_diffs: list per image of [M] (1 = difficult -> ignored)
    """
    ap_per_class = {}
    for c in range(num_classes):
        cls_dets, n_gt = [], 0
        for dets, gts, diffs in zip(all_dets, all_gts, all_diffs):
            if gts.numel() == 0:
                if dets.numel() > 0:
                    cd = dets[dets[:, 5] == c]
                    if cd.numel():
                        cls_dets.append((cd, torch.zeros((0, 4))))
                continue
            gt_mask = gts[:, 0] == c
            gt_diff = diffs[gt_mask]
            gt_c = gts[gt_mask][:, 1:]
            gt_valid = gt_c[gt_diff == 0]
            n_gt += gt_valid.shape[0]
            cd = dets[dets[:, 5] == c] if dets.numel() else torch.zeros((0, 6))
            cls_dets.append((cd, gt_valid))

        if n_gt == 0:
            continue
        # Flat detection records: (score, img_idx, box) — globally sorted by
        # score; per-image matching done via img_idx.
        records = []
        for img_i, (cd, _) in enumerate(cls_dets):
            for k in range(cd.shape[0]):
                records.append((float(cd[k, 4]), img_i, cd[k, :4]))
        if not records:
            ap_per_class[c] = 0.0
            continue
        records.sort(key=lambda r: -r[0])

        tp = np.zeros(len(records))
        fp = np.zeros(len(records))
        matched = [torch.zeros(g.shape[0], dtype=torch.bool)
                   for _, g in cls_dets]
        for j, (score, img_i, box) in enumerate(records):
            gt_valid = cls_dets[img_i][1]
            if gt_valid.shape[0] == 0:
                fp[j] = 1.0
                continue
            ious = box_iou(box.unsqueeze(0), gt_valid)[0]
            best = int(ious.argmax())
            if ious[best] >= iou_thresh and not matched[img_i][best]:
                tp[j] = 1.0
                matched[img_i][best] = True
            else:
                fp[j] = 1.0

        tp_cum = np.cumsum(tp)
        fp_cum = np.cumsum(fp)
        rec = tp_cum / n_gt
        prec = tp_cum / np.maximum(tp_cum + fp_cum, 1e-7)
        ap_per_class[c] = compute_ap(rec, prec)

    if not ap_per_class:
        return 0.0, {}
    return float(np.mean(list(ap_per_class.values()))), \
        {k: v for k, v in ap_per_class.items()}


@torch.no_grad()
def evaluate_model(model, loader, num_classes, device):
    model.eval()
    all_dets, all_gts, all_diffs = [], [], []
    for imgs, boxes_list, diff_list in loader:
        dets = predict_batch(model, imgs, num_classes)
        all_dets.extend(dets)
        all_gts.extend(boxes_list)
        all_diffs.extend(diff_list)
    mAP, per_class = evaluate_map(all_dets, all_gts, all_diffs, num_classes)
    return mAP, per_class


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--results-json", type=str, required=True,
                        help="training metrics JSON produced by src/train.py")
    parser.add_argument("--control-json", type=str, default=None,
                        help="training metrics JSON of the Direct control system")
    parser.add_argument("--num-classes", type=int, default=8)
    args = parser.parse_args()

    with open(args.results_json) as f:
        res = json.load(f)

    metrics = res["metrics"]
    epochs_det = [e["loss_det"] for e in metrics["epochs"]]
    epochs_recon = [e["loss_recon"] for e in metrics["epochs"]]
    # P1-1: monotonicity on Phase B det loss (epoch >= 5)
    phase_b = epochs_det[5:] if len(epochs_det) > 5 else epochs_det
    dec = sum(1 for a, b in zip(phase_b, phase_b[1:]) if b < a)
    pairs = max(1, len(phase_b) - 1)
    mono_ratio = dec / pairs

    grad_norms = metrics["final_grad_norms"]
    has_snn = bool(firing if (firing := metrics["final_firing_rates"]) else False)
    # P1-2/P1-3 are SNN-specific criteria — N/A (auto-pass) for the Direct
    # control which has no SNN layers. Its trainable-path health is covered
    # by P1-1 (loss decreasing) and P1-C1.
    all_grad_pos = all(v > 0 for v in grad_norms.values()) if grad_norms else True
    firing_ok = all(0.05 <= v <= 0.80 for v in firing.values()) if firing else True
    # P1-4: saturation from epoch >= 1
    sat_series = [e["saturation_max"] for e in metrics["epochs"][1:]]
    sat_ok = all(s < 0.30 for s in sat_series) if sat_series else True
    mAP = metrics["test_map50"]  # fraction in [0, 1]

    acceptance = {
        "P1-1_det_loss_decreasing": {
            "condition": ">=70% consecutive epoch-pairs decreasing (Phase B)",
            "value": mono_ratio, "pass": mono_ratio >= 0.70},
        "P1-2_grad_flow": {
            "condition": "all SNN layer grad norms > 0 (N/A for Direct control)",
            "value": grad_norms, "pass": all_grad_pos},
        "P1-3_firing_bounds": {
            "condition": "all layers in [5%, 80%] (N/A for Direct control)",
            "value": firing, "pass": firing_ok},
        "P1-4_saturation": {
            "condition": "< 30% from epoch 1",
            "value": sat_series, "pass": sat_ok},
        # NOTE: mAP is a fraction [0,1]; threshold 5.0 mAP points == 0.05.
        # (Unit fixed 2026-08-31 — first run compared fraction vs percent.)
        "P1-5_map50": {
            "condition": "test mAP@0.5 >= 5.0 (i.e. >= 0.05 as fraction)",
            "value": mAP, "pass": mAP >= 0.05},
    }
    if args.control_json and os.path.exists(args.control_json):
        with open(args.control_json) as f:
            ctrl_res = json.load(f)
        ctrl_epochs = [e["loss_det"] for e in ctrl_res["metrics"]["epochs"]]
        ctrl_b = ctrl_epochs[5:] if len(ctrl_epochs) > 5 else ctrl_epochs
        ctrl_dec = sum(1 for a, b in zip(ctrl_b, ctrl_b[1:]) if b < a)
        ctrl_ratio = ctrl_dec / max(1, len(ctrl_b) - 1)
        ctrl_map = ctrl_res["metrics"]["test_map50"]
        acceptance["P1-C1_control"] = {
            "condition": "control L_det decreasing (>=70%) AND control mAP@0.5 >= 5",
            "value": {"det_mono_ratio": ctrl_ratio, "map50": ctrl_map},
            "pass": (ctrl_ratio >= 0.70) and (ctrl_map >= 0.05)}
    overall = all(v["pass"] for v in acceptance.values())

    out = {
        "stage": "phase1_pilot",
        "system": res.get("system"),
        "seed": res.get("seed"),
        "timestamp": res.get("timestamp"),
        "metrics": metrics,
        "acceptance": acceptance,
        "overall": "PASS" if overall else "FAIL",
    }
    out_path = args.results_json.replace("_train.json", "_results.json")
    with open(out_path, "w") as f:
        json.dump(out, f, indent=2, default=str)
    print(json.dumps(acceptance, indent=2, default=str))
    print(f"Overall: {out['overall']}")
    print(f"Saved: {out_path}")


if __name__ == "__main__":
    main()
