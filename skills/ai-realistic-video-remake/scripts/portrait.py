"""Single-lead performance transfer with pose gating and flow-aligned detail."""
from dataclasses import dataclass

import cv2 as cv
import numpy as np
import onnxruntime as ort

from models import CACHE

ARC = np.array([[38.2946, 51.6963], [73.5318, 51.5014], [56.0252, 71.7366],
                [41.5493, 92.3655], [70.7299, 92.2041]])


def smoothstep(start, end, value):
    x = np.clip((value - start) / (end - start), 0, 1)
    return x * x * (3 - 2 * x)


def session(path, accelerate=False):
    options = ort.SessionOptions()
    options.intra_op_num_threads = 5
    options.log_severity_level = 3
    options.add_session_config_entry("session.intra_op.allow_spinning", "0")
    providers = ["CPUExecutionProvider"]
    if accelerate and "CoreMLExecutionProvider" in ort.get_available_providers():
        cache = CACHE / "coreml"
        cache.mkdir(parents=True, exist_ok=True)
        providers.insert(0, ("CoreMLExecutionProvider", {
            "MLComputeUnits": "CPUAndGPU", "ModelFormat": "MLProgram",
            "RequireStaticInputShapes": "1", "ModelCacheDirectory": str(cache)
        }))
    return ort.InferenceSession(str(path), options, providers=providers)


def blob(image, center=0, scale=1 / 255):
    return cv.dnn.blobFromImage(image, scalefactor=scale, mean=(center,) * 3, swapRB=True)


def read_image(path):
    image = cv.imread(str(path), cv.IMREAD_COLOR)
    if image is None:
        raise ValueError(f"无法读取图像 {path}")
    return image


def alignment(points, template):
    """Least squares similarity fit with the same scale on both axes."""
    xy = points - points.mean(axis=0)
    uv = template - template.mean(axis=0)
    denom = (xy ** 2).sum()
    if denom < 1:
        raise ValueError("五官位置无效，请更换清晰的正面参考图")
    a = (xy * uv).sum() / denom
    b = (xy[:, 0] * uv[:, 1] - xy[:, 1] * uv[:, 0]).sum() / denom
    rotation = np.array([[a, -b], [b, a]])
    return np.column_stack((rotation, template.mean(axis=0) - rotation @ points.mean(axis=0)))


class Detector:
    def __init__(self, path):
        self.model = session(path)

    def landmarks(self, frame):
        height, width = frame.shape[:2]
        ratio = 512 / max(height, width)
        small = cv.resize(frame, (round(width * ratio), round(height * ratio)))
        h, w = small.shape[:2]
        small = cv.copyMakeBorder(small, 0, -h % 32, 0, -w % 32, cv.BORDER_CONSTANT)
        predictions = self.model.run(None, {"input": blob(small, 127.5, 1 / 128)})
        faces = []
        for level, stride in enumerate((8, 16, 32)):
            scores = predictions[level].ravel()
            ids = np.flatnonzero(scores > .36)
            if not len(ids):
                continue
            columns = small.shape[1] // stride
            grid = np.stack((ids // 2 % columns, ids // 2 // columns), axis=1)
            offsets = predictions[level + 6][ids].reshape(-1, 5, 2)
            points = (offsets + grid[:, None, :]) * (stride / ratio)
            for score, face in zip(scores[ids], points):
                span = np.linalg.norm(face[:2].mean(axis=0) - face[3:].mean(axis=0))
                if span > .057 * min(width, height):
                    faces.append((score, face, span))
        if not faces:
            return None
        # Combine neighboring anchors on the lead. Skip ambiguous, similarly sized faces.
        score, best, span = max(faces, key=lambda item: item[0] * item[2])
        group = []
        for confidence, pts, length in faces:
            if np.linalg.norm(pts[2] - best[2]) < span * .5:
                group.append((confidence, pts))
            elif length > span * .72 and confidence > score * .75:
                return None
        return np.average([p for _, p in group], 0, weights=[s ** 3 for s, _ in group])


def identity(detector, portrait, paths):
    import onnx
    image = read_image(portrait)
    points = detector.landmarks(image)
    if points is None:
        raise ValueError("参考图应有一张清晰、可辨的正面或微侧脸")
    crop = cv.warpAffine(image, alignment(points, ARC), (112, 112), borderMode=cv.BORDER_REPLICATE)
    recognition = session(paths["arcface_w600k_r50"])
    vector = recognition.run(None, {"input": blob(crop, 127.5, 1 / 127.5)})[0]
    network = onnx.load(str(paths["swap"]), load_external_data=False)
    weight = next(t for t in network.graph.initializer if list(t.dims) == [512, 512])
    mapped = vector @ onnx.numpy_helper.to_array(weight)
    return (mapped / np.linalg.norm(mapped)).astype(np.float32)


@dataclass
class Detail:
    inverse: np.ndarray
    color: np.ndarray
    gray: np.ndarray
    strength: float


class Portrait:
    def __init__(self, portrait, paths, cpu, strength):
        self.detector = Detector(paths["scrfd_2.5g"])
        self.source = identity(self.detector, portrait, paths)
        self.swap = session(paths["swap"], not cpu)
        self.enhance = session(paths["gpen_bfr_512"], not cpu)
        self.flow = cv.DISOpticalFlow_create(cv.DISOPTICAL_FLOW_PRESET_FAST)
        self.flow.setFinestScale(0)
        self.flow.setVariationalRefinementIterations(1)
        self.strength = strength
        self.y, self.x = np.mgrid[:512, :512].astype(np.float32)
        radius = ((self.x - 256) / 183) ** 2 + ((self.y - 255) / 218) ** 2
        mask = 1 - smoothstep(.75, 1, radius)
        mask *= 1 - (1 - smoothstep(146, 177, self.y)) * (1 - smoothstep(30, 76, abs(self.x - 256)))
        self.mask = mask * smoothstep(65, 155, self.y) * (1 - smoothstep(405, 466, self.y))
        self.count = 0
        self.previous_points = None

    def process(self, frame):
        points = self.detector.landmarks(frame)
        previous = self.previous_points
        self.previous_points = points
        if points is None:
            return None
        span = np.linalg.norm(points[1] - points[0])
        if previous is not None and np.linalg.norm(previous[2] - points[2]) < .23 * span:
            points = .80 * points + .20 * previous
        forward = alignment(points, (ARC + [8, 0]) * 4)
        mapped = cv.transform(points[None], forward)[0]
        # A profile collapses projected eye separation. Fade out before the far eye disappears.
        gain = float(smoothstep(.48, .91, (mapped[1, 0] - mapped[0, 0]) / 140))
        if gain < .01:
            return None
        original = cv.warpAffine(frame, forward, (512, 512), borderMode=cv.BORDER_REPLICATE)
        crop = cv.resize(original, (128, 128), interpolation=cv.INTER_AREA)
        result = self.swap.run(None, {"target": blob(crop), "source": self.source})[0]
        face = cv.resize(result[0].transpose(1, 2, 0), (512, 512), interpolation=cv.INTER_CUBIC)
        tensor = (face * 2 - 1).transpose(2, 0, 1)[None]
        restored = self.enhance.run(None, {"input": tensor})[0]
        color = np.clip(restored[0, ::-1].transpose(1, 2, 0) * 127.5 + 127.5, 0, 255).astype(np.uint8)
        gray = cv.cvtColor(color, cv.COLOR_BGR2GRAY)
        color = cv.addWeighted(color, .84, cv.cvtColor(gray, cv.COLOR_GRAY2BGR), .16, 0)
        # Bring broad illumination back toward the performance plate.
        original_light = cv.GaussianBlur(cv.resize(original, (64, 64)), (0, 0), 7)
        new_light = cv.GaussianBlur(cv.resize(color, (64, 64)), (0, 0), 7)
        offset = np.clip(original_light.astype(np.float32) - new_light, -17, 17)
        color = np.clip(color + cv.resize(offset, (512, 512)) * .52, 0, 255).astype(np.uint8)
        self.count += 1
        return Detail(cv.invertAffineTransform(forward), color, cv.resize(gray, (256, 256)),
                      gain * self.strength)

    def apply(self, frame, previous, current, following):
        if current is None:
            return
        # Align neighbors locally. Downweight occlusion, rapid speech and blinks.
        detail = current.color.astype(np.float32)
        mass = np.ones((512, 512, 1), np.float32)
        for neighbor in (previous, following):
            if neighbor is None:
                continue
            motion = self.flow.calc(current.gray, neighbor.gray, None)
            dx, dy = cv.split(cv.resize(motion, (512, 512)) * 2)
            warped = cv.remap(neighbor.color, self.x + dx, self.y + dy, cv.INTER_LINEAR)
            residual = cv.cvtColor(cv.absdiff(current.color, warped), cv.COLOR_BGR2GRAY)
            error = cv.blur(residual, (7, 7)).astype(np.float32)
            confidence = (.82 / (1 + (error / 14) ** 2))[:, :, None]
            detail += warped * confidence
            mass += confidence
        size = frame.shape[1], frame.shape[0]
        alpha = cv.warpAffine(self.mask * current.strength, current.inverse, size)
        layer = cv.warpAffine((detail / mass).astype(np.uint8), current.inverse, size, flags=cv.INTER_CUBIC)
        cv.blendLinear(layer, frame, alpha, 1 - alpha, dst=frame)
