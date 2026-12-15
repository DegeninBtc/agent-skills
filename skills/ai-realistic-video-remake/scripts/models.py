"""Fetch selected ONNX weights on request, or check local files offline."""
import argparse
import hashlib
import os
import subprocess
import tempfile
from pathlib import Path

CACHE = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache")) / "ai-realistic-video-remake"
DEFAULT_DIR = CACHE / "models"
FUSION = "https://github.com/facefusion/facefusion-assets/releases/download/models-3.0.0/"
RVM = "https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/"
# GitHub release asset IDs provide a second route to exactly the same bytes.
ASSETS = {
    "rvm": 44993186,
    "scrfd_2.5g": 186898359,
    "arcface_w600k_r50": 186886207,
    "swap": 186895798,
    "gpen_bfr_512": 186895070,
}
FILES = {
    "rvm": (RVM + "rvm_mobilenetv3_fp32.onnx", "88d4531297118f595bf2fd60f6f566aec2e559393802d1f436c380f0cbbd2828"),
    "scrfd_2.5g": (FUSION + "scrfd_2.5g.onnx", "2c07342347cef21a619c49dd5664fb8c09570ae9eda5bff3e385c11eafc45ada"),
    "arcface_w600k_r50": (FUSION + "arcface_w600k_r50.onnx", "f1f79dc3b0b79a69f94799af1fffebff09fbd78fd96a275fd8f0cbbea23270d1"),
    "swap": (FUSION + "inswapper_128_fp16.onnx", "c4eccca86ad177586c85c28bf1a64a9d9ed237e283a15818d831f7facfd3f420"),
    "gpen_bfr_512": (FUSION + "gpen_bfr_512.onnx", "d5f066b9068a8b74217f9712e28e875a6144629b108a6f7355acbdb3a2832c54"),
}


def verify(path, expected):
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    if digest != expected:
        raise ValueError(f"权重校验失败，检查文件或重新下载到空目录：{path}")


def fetch(path, url, checksum):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        temporary = Path(stream.name)
    try:
        print(f"下载 {path.name}", flush=True)
        project = url.removeprefix("https://github.com/").split("/releases/")[0]
        asset = f"https://api.github.com/repos/{project}/releases/assets/{ASSETS[path.stem]}"
        command = [
            "curl", "--fail", "--silent", "--show-error", "--location",
            "--proto", "=https", "--proto-redir", "=https", "--connect-timeout", "12",
            "--speed-limit", "1024", "--speed-time", "40", "--max-time", "1800",
            "--output", str(temporary)
        ]
        result = subprocess.run(command + [url])
        if result.returncode:
            print("切换到同一 GitHub Release 的资源接口", flush=True)
            subprocess.run(command + ["-H", "Accept: application/octet-stream", asset], check=True)
        verify(temporary, checksum)
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def models(folder, portrait, background, download=False):
    paths = {}
    for key, (url, checksum) in FILES.items():
        needed = background if key == "rvm" else portrait
        if not needed:
            continue
        path = folder.expanduser() / (key + ".onnx")
        original = path.with_name(url.rsplit("/", 1)[-1])
        if not path.exists() and original.exists():
            path = original
        if path.is_file():
            verify(path, checksum)
        elif download:
            fetch(path, url, checksum)
        else:
            raise FileNotFoundError(f"缺少 {path}，可先运行 scripts/models.py --download")
        paths[key] = path
    return paths


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--models", type=Path, default=DEFAULT_DIR)
    parser.add_argument("--only", choices=("background", "portrait"), help="只检查或下载所选任务的模型")
    parser.add_argument("--download", action="store_true", help="允许下载缺失的权重")
    args = parser.parse_args()
    try:
        verified = models(args.models, args.only != "background", args.only != "portrait", args.download)
        print("SHA-256 校验通过", ", ".join(verified))
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"{error}\n")
