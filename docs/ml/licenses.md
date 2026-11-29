# Intelligence licenses and artifact provenance

Reviewed for this implementation on Nov 29, 2026. Distribution metadata and notice-file locations are saved in [dependency-licenses.json](dependency-licenses.json). The existing application requirements are unchanged. Generated images are owned synthetic fixtures, watermarked; no customer images or external datasets are included.

| Component | Version / license | Status / source |
| --- | --- | --- |
| RapidOCR | 3.4.2, Apache-2.0 | Installed. [Official license](https://github.com/RapidAI/RapidOCR/blob/main/LICENSE); inspected installed RapidOCROutput boxes/txts/scores API |
| Bundled PP-OCRv4 detection/recognition and mobile-v2 classifier | SHA pins in apps/vision/models.lock.json; PaddleOCR-derived Apache-2.0 | Prepared locally from pinned wheel; not committed. [PaddleOCR license](https://github.com/PaddlePaddle/PaddleOCR/blob/main/LICENSE) |
| ONNX Runtime | 1.23.2, MIT | CPU inference only; [official project](https://github.com/microsoft/onnxruntime) |
| OpenCV Python | 4.11.0.86, Apache-2.0 wrapper/core; inspect third-party wheel notices | RapidOCR declares the regular opencv-python dependency. No need for a display server; Docker includes runtime libraries. [Packaging repository](https://github.com/opencv/opencv-python) |
| NumPy | 2.2.6, BSD-3-Clause | Vision/offline only; absent from API requirements |
| zxing-cpp | 2.3.0, Apache-2.0 | Local barcode decoder; [official repository](https://github.com/zxing-cpp/zxing-cpp) |
| FastAPI / Uvicorn / Pydantic / HTTPX | Pinned requirements, MIT / BSD licenses as recorded in metadata | Service web/runtime support; no external AI calls |
| Pillow | 11.2.1, HPND | Image verification, EXIF orientation and synthetic generation |
| Remaining transitive Python distributions | Exact installed versions/notices in dependency-licenses.json | Includes pyclipper, Shapely/GEOS, YAML, OmegaConf, requests, logging, protobuf and symbolic runtime dependencies. Shapely's bundled GEOS has LGPL notices; preserve distribution notices when packaging. |
| Local display font | System Arial (macOS, not redistributed) / DejaVu (Linux distribution license) | No network font download; user can supply VISION_FONT_PATH |
| Optional CLIP-family scene weights | Not installed or redistributed | OpenAI CLIP source is [MIT](https://github.com/openai/CLIP/blob/main/LICENSE), but no pinned reviewed weight/export/embedding artifact has been prepared for this build. Do not claim scene inference. |
| Optional OnnxTR | Not installed | Optional comparison not implemented/evaluated |
| RF-DETR / TRODO / lamp datasets | Not downloaded or trained in M1 | Future M5; verify exact model variant and dataset export license before use |
| BLAST-Lite / Open-Meteo | Not installed/fetched in M1 | Future M4; retain source/license discrepancy and attribution when implemented |
| EVBattery / Dynamic-VAE | Not downloaded or shipped | Non-commercial/research-only restriction remains; unknown code license excluded |
| Ultralytics / CarDD | Excluded | No AGPL runtime and no automatic gated-dataset download |

Package metadata is evidence of declared licensing, not proof that every optional binary/model artifact has identical terms. Preserve wheels' bundled notices; review exact distribution artifacts before an external release. No weights or private data have been uploaded. Main API consumes only pure Python shared rules plus Pillow/HTTPX; optional heavy imports occur in the separate process/service.

## Optional scene export

[OpenCLIP](https://github.com/mlfoundations/open_clip) and [LAION ViT-B/32 laion2B-s34B-b79K weights](https://huggingface.co/laion/CLIP-ViT-B-32-laion2B-s34B-b79K) identify MIT licenses (reviewed Nov 29, 2026). No scene weights are shipped or downloaded in this build. Model-card deployment limitations require fixed-taxonomy in-domain evaluation. The offline requirements list uninstalled PyTorch/torchvision (BSD-style), OpenCLIP (MIT), ONNX (Apache-2.0), and ONNX Runtime (MIT); verify their complete transitive license notices on the training machine. No installed-license or export-success claim is made for these optional packages.

## M3 synthetic backtest and plotting

Kalman rules and the synthetic trajectory generator are original project code; no external training dataset or learned weights are used. Matplotlib 3.10.7 (Matplotlib/PSF-style license) is an offline plotting dependency only. Its installed dependency metadata and bundled notice locations are recorded in dependency-licenses.json; neither Matplotlib nor NumPy is added to the main API requirements. The script-generated comparison figure and JSON are synthetic results, not manufacturer evidence.
