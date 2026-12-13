"""GPU_On v0.3.0: batch benchmark executed inside a Kaggle GPU kernel.

This is deliberately not an always-on service or a synchronous API backend.
GitHub Actions submits this script to Kaggle and downloads its JSON result.
"""
from __future__ import annotations

import json
import statistics
import time
from pathlib import Path

import torch


def _median_seconds(fn, *, warmups: int = 2, repeats: int = 5, cuda: bool = False) -> float:
    for _ in range(warmups):
        fn()
    if cuda:
        torch.cuda.synchronize()

    samples = []
    for _ in range(repeats):
        if cuda:
            torch.cuda.synchronize()
        started = time.perf_counter()
        fn()
        if cuda:
            torch.cuda.synchronize()
        samples.append(time.perf_counter() - started)
    return statistics.median(samples)


def benchmark_size(size: int, device: torch.device) -> dict:
    generator = torch.Generator(device="cpu").manual_seed(20261213 + size)
    a_cpu = torch.randn((size, size), generator=generator, dtype=torch.float32)
    b_cpu = torch.randn((size, size), generator=generator, dtype=torch.float32)

    cpu_seconds = _median_seconds(lambda: torch.matmul(a_cpu, b_cpu))
    a_gpu = a_cpu.to(device)
    b_gpu = b_cpu.to(device)

    def gpu_matmul():
        return torch.matmul(a_gpu, b_gpu)

    gpu_seconds = _median_seconds(gpu_matmul, cuda=True)
    gpu_result = gpu_matmul()
    torch.cuda.synchronize()
    cpu_reference = torch.matmul(a_cpu, b_cpu)
    torch.testing.assert_close(gpu_result.cpu(), cpu_reference, rtol=1e-4, atol=1e-3)

    return {
        "size": size,
        "cpu_median_ms": round(cpu_seconds * 1000, 3),
        "gpu_median_ms": round(gpu_seconds * 1000, 3),
        "speedup": round(cpu_seconds / gpu_seconds, 3) if gpu_seconds else None,
        "correctness": "passed",
    }


def main() -> None:
    if not torch.cuda.is_available():
        raise RuntimeError("Kaggle did not provide a CUDA GPU to this kernel.")

    torch.set_num_threads(max(1, min(8, torch.get_num_threads())))
    device = torch.device("cuda:0")
    results = {
        "project": "GPU_On",
        "version": "0.3.0",
        "provider": "Kaggle",
        "backend": "PyTorch CUDA",
        "gpu_name": torch.cuda.get_device_name(device),
        "torch_version": torch.__version__,
        "cuda_version": torch.version.cuda,
        "measurements": [benchmark_size(size, device) for size in (512, 1024, 2048)],
        "notes": [
            "Batch execution submitted by GitHub Actions.",
            "This benchmark does not expose a persistent GPU service or synchronous REST endpoint.",
            "Timings include kernel execution; data transfer is measured separately by design and is not included.",
        ],
    }

    output_dir = Path("/kaggle/working")
    if not output_dir.exists():
        output_dir = Path.cwd()
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / "benchmark-results.json"
    output_path.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
