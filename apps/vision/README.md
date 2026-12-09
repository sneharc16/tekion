# VoltLens vision service

Team-hosted image analysis; proposals only. No LLM, paid API, third-party image upload or runtime model download. The main API still needs durable upload storage: inference hosting does not make a Vercel function filesystem persistent.

## Local

From repository root:

```sh
.venv/bin/pip install -r apps/vision/requirements.txt
.venv/bin/python scripts/ml/prepare_ocr.py
VISION_SERVICE_SECRET=YOUR_PRIVATE_32_OR_MORE_CHARACTER_VALUE .venv/bin/python -m uvicorn apps.vision.app:app --host 127.0.0.1 --port 7860
```

The prepare script only copies bundled RapidOCR 3.4.2 model files after checking `models.lock.json` SHA256 pins. Weights remain gitignored. A local font is required: DejaVu on Linux, Arial from the local macOS installation, or VISION_FONT_PATH. All RapidOCR runtime downloads are disabled. Models and text remain data.

For local inprocess inference set `VISION_PROVIDER=inprocess`; dependencies and prepared models must be available to that Python interpreter. Main API requirement files remain unchanged. `DATA_MODE=fixture` permits local inference but never calls a remote vision service.

## Container / hosts (prepared, not deployed)

```sh
docker build -f apps/vision/Dockerfile -t voltvault-vision .
docker run --rm -p 7860:7860 --env-file /PATH/TO/PRIVATE-VISION-ENV voltvault-vision
curl --fail http://localhost:7860/healthz
```

Build from the repository root after prepare_ocr.py, so ignored local weights are in the Docker build context. The container runs as UID 1000. `PORT` defaults to 7860. Docker execution was not available in the current environment; the image must be built/tested by the team before deployment.

Hugging Face Spaces: create a team-owned Docker SDK Space, set app_port 7860, configure VISION_SERVICE_SECRET as a private Space secret, and use the repository-root build context/Dockerfile. Put the weights in a private/team-controlled build artifact or bake only the reviewed bundled OCR weights; never include dealer images. If the host requires a root Dockerfile, copy this Dockerfile into the deployment staging directory, not over the application's configuration.

Render/Railway/Fly: deploy the same image, supply PORT and the shared secret, expose HTTPS and use GET /healthz for readiness. These are hosting instructions, not executed deployment claims. **Wake the service before the demo**; free tiers may sleep. Run `curl --fail https://YOUR-TEAM-VISION-HOST/healthz` and confirm OCR is active, then send a sample through the application before presenting.

Main API environment:

```
VISION_PROVIDER=service
VISION_SERVICE_URL=https://YOUR-TEAM-VISION-HOST
VISION_SERVICE_SECRET=the-same-private-32-plus-character-secret
VISION_TIMEOUT_S=20
DATA_MODE=live
```

Do not expose the secret in VITE_ variables. Exact public browser origins, SESSION_SECRET, secure cookies, persistent DB and durable uploads remain mandatory host setup. Root vercel.json still proxies to the existing upstream backend; it does not deploy this service.

## Protocol and boundaries

POST /v1/analyze: multipart `image`, JSON-string `options` with allowed tasks. X-VV-Timestamp is Unix seconds; X-VV-Signature is hex HMAC-SHA256(secret, timestamp + '.' + SHA256(exact multipart body)). Maximum skew 300s; authentication occurs before parsing images. Request is bounded to 9MB, image to 8MB/20MP. PNG/JPEG/WebP are verified with Pillow. One killable subprocess bounds all requested tasks together by VISION_TIMEOUT_S (default 20s), a stricter aggregate limit than separate unbounded task workers.

OCR returns normalized boxes, text and scores. Shared pure-Python rules create fields; the main API recomputes them from OCR instead of trusting service-provided health values. Native/text fallback has no boxes and never invents locations. Geometry-free providers retain a complete field list.

Scene classification and detector weights are not installed in M1. They return model_not_installed. Required scene export and real-photo evaluation remain pending acceptance work; no scene accuracy is claimed. Quality thresholds are provisional; see docs/ml/vision-eval.json for actual synthetic evaluation and calibration candidate scores.

RapidOCR declares an opencv-python dependency, so this service pins that wheel (rather than installing overlapping headless/full cv2 distributions). Linux runtime libraries are installed in the Dockerfile; no GPU/display server is needed. Other optional model families remain outside the main API environment.

### Optional cluster detectors

The odometer/lamp tasks remain `model_not_installed` until a team-reviewed Nano/Small ONNX manifest and hash-matching weights are installed. See `ml/detectors/README.md` for GPU training, COCO conversion, held-out predictions, evaluation and explicit hash-verified fetching. No training package runs in this service. EV-specific lamp classes have data/evaluation gates. Detector flags stay private and never confirm or exclude readings. All trained detector metrics are currently Not yet evaluated.

## CPU-only synthetic prototype

After `prepare_ocr.py`, run `.venv/bin/python scripts/ml/build_synthetic_prototype.py --n 840 --test-n 280 --seed 23 --ocr-limit 20` and `.venv/bin/python scripts/ml/build_ledger.py`. Set `VISION_SYNTHETIC_MODELS=true` only for an explicit prototype demonstration. It selects actual CPU-trained ridge heads and contour proposals instead of unavailable OpenCLIP/RF-DETR artifacts. All outputs identify synthetic training; real-photo performance is unverified. Images/model weights remain ignored. No GPU or external dataset/download is required. The service container must include the locally generated model/manifest before the flag is enabled; Docker execution remains untested here.
