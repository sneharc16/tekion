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

## M4 physics scenarios and climate inputs

BLAST-Lite 1.1.3 was installed in a separate Python 3.12 environment and its actual API inspected. The [upstream repository](https://github.com/NatLabRockies/BLAST-Lite) LICENSE is BSD-3-style, while PyPI metadata declares Apache; retain this discrepancy rather than treating them as interchangeable. The exact upstream LICENSE and NOTICE accompany the two example EV duty profiles in `ml/cohort/profiles/`. Input URLs, immutable upstream revision, download timestamps and SHA-256 values are in `ml/cohort/inputs.json`. No BLAST package is shipped in the main API.

Hourly 2025 ambient temperatures for San Francisco, Phoenix, Minneapolis and Chicago come from [Open-Meteo Historical Weather](https://open-meteo.com/en/docs/historical-weather-api), with Open-Meteo/underlying reanalysis attribution. Open-Meteo data is CC BY 4.0; its free API is offered for non-commercial use. These files are attributed simulation inputs, not pack temperatures or lifetime vehicle histories. Runtime makes no weather calls. [Terms](https://open-meteo.com/en/terms).

[cohort-environment.json](cohort-environment.json) records the exact installed offline environment, declared licenses and bundled notice paths. The build used NumPy 1.26.4, pandas 2.3.3, SciPy 1.17.1 and BLAST-Lite 1.1.3. BLAST's h5pyd dependency required setuptools 75.6.0 for Python 3.12's removed distutils module. The installed plotting/Pillow versions in this isolated build differ from the optional full `requirements-ml.txt` pins; no claim is made that the full scene/training toolchain was installed. Preserve each wheel's notices when redistributing an offline environment.

Geotab's [Jan 13, 2026 press release](https://www.geotab.com/uk/press-release/ev-battery-health-degradation-fast-charging-study/) is cited aggregate context only; no research dataset or trained VIN model is implied.

## M5 optional detectors

The prepared training pin is RF-DETR 1.12.1 (`ml/detectors/requirements-train.txt`), restricted to Apache-2.0 Nano/Small variants. It was not installed, trained or exported here; platform-licensed variants and Ultralytics remain excluded. The shipped inference path imports only existing ONNX Runtime/OpenCV/NumPy dependencies in the vision service. No RF-DETR package is added to either runtime.

TRODO v1 ([DOI 10.17632/6y8m379mkt.1](https://data.mendeley.com/datasets/6y8m379mkt/1), authors Yürekli/Yılmazel/Mouheb) and [Car Dashboard Icons by Test](https://universe.roboflow.com/test-ogkz5/car-dashboard-icons) declare CC BY 4.0. Public descriptions/export formats were reviewed; no real image datasets were downloaded or distributed. Raw TRODO annotation conversion remains blocked until inspection. Team-labelled EV photos require the team's own rights and retention policy. Dataset/model licence provenance must accompany future training exports; no fictitious weight hashes are committed.

## Synthetic CPU prototype alternative

Owner explicitly approved original synthetic datasets and CPU training instead of requiring unavailable real datasets/GPU. `ml/synthetic/dataset.py`, region proposal rules and ridge model are original project code; no new external dataset, scene weight or detector weight is imported. Pillow's bundled default font is used under its distribution terms. NumPy/OpenCV/Pillow are the already-recorded vision dependencies; no package was added. Preserve their notices. Learned weights and generated full datasets remain ignored; only code, hash pins, evaluation and seven visibly synthetic sample scenes are committed. Original RF-DETR/TRODO/OpenCLIP claims above remain unexecuted; do not attribute their architecture or datasets to this alternative.
