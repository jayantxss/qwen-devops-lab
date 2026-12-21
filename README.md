# Qwen DevOps Lab

An approachable starter project for adapting **Qwen3-8B** to DevOps and SRE support with **Unsloth QLoRA** on Google Colab, then exporting the result for local use with Ollama.

> **This repository does not contain model weights and does not train anything automatically.** The notebook runs only when you open it and execute the cells in a Colab GPU runtime. Treat the starter dataset as a learning example, not enough data for a dependable specialist model.

## What you'll build

The first experiment is supervised fine-tuning (SFT): the model learns from examples of questions and good answers. It uses 4-bit quantized loading and LoRA adapters to reduce training memory. It does **not** retrain all 8 billion model parameters.

The included examples demonstrate safe, read-only troubleshooting patterns for Kubernetes, CI/CD, shell and Python, Ansible, Terraform, incident management, AIOps, and MLOps. The notebook:

1. Loads the public `unsloth/Qwen3-8B` checkpoint in 4-bit mode.
2. Formats the sample conversations with Qwen3's chat template.
3. Trains and evaluates a small LoRA adapter.
4. Saves the adapter and exports a `Q4_K_M` GGUF for Ollama to Google Drive.

### Open the notebook in Colab

[Open the Qwen3-8B Unsloth notebook](https://colab.research.google.com/github/jayantxss/qwen-devops-lab/blob/feature/qwen_fix_800/notebooks/qwen3_8b_unsloth_colab.ipynb)

In Colab, select **Runtime → Change runtime type → T4 GPU** (if offered), then run cells from top to bottom. Colab GPU access, session duration, and storage depend on your account and current availability; a GPU is not guaranteed. The notebook checks for CUDA and stops with an explanation if it is unavailable.

## First run

1. Run the dataset check locally with Python 3.10 or later:

   ```bash
   python scripts/validate_dataset.py
   python -m unittest discover -s tests -v
   ```

2. Open the notebook using the Colab link above and run it with a GPU runtime.
3. The first run downloads the model and libraries; allow time and disk space for both.
4. When training and export finish, find the files in `MyDrive/qwen-devops-lab/`.
5. Download the `.gguf` file to your Mac and create a file named `Modelfile` beside it:

   ```text
   FROM ./qwen3-devops-q4_k_m.gguf
   PARAMETER num_ctx 8192
   ```

   The 8,192-token setting is an inference context budget. It covers the prompt and
   generated response together; place the most important incident context near the
   beginning and avoid pasting secrets or private runbooks.

6. In Terminal, from that folder:

   ```bash
   ollama create devops-qwen3 -f Modelfile
   ollama run devops-qwen3
   ```

   The exact GGUF filename is printed by the notebook. Use that filename in `FROM`.

The tuned model is a separate Ollama model named `devops-qwen3`; it does not overwrite your original `qwen3:8b`.

## About your Mac mini

Using the 24 GiB / 256 GB specifications you provided: a quantized 8B model is a reasonable **local inference** target for Ollama, though memory available for long context and other apps will be lower than the installed amount. Keep extra SSD space available for model files, caches, and updates; an external SSD can help. Unsloth's standard QLoRA notebook is designed for CUDA GPUs, so Google Colab is the simpler training route than trying to run that notebook on Apple Silicon. You can use Ollama on the Mac after downloading the exported GGUF.

## Improve the data before relying on it

The seed file has 800 synthetic examples, balanced across 12 areas. It demonstrates the workflow but should not be considered a dependable production fine-tune. To improve it:

- Add a few hundred carefully reviewed, varied examples first; build toward a larger dataset only when the evaluation shows a need.
- Use realistic but **synthetic or explicitly sanitized** cases. Never commit company incident logs, customer data, credentials, tokens, private keys, internal hostnames, or proprietary runbooks.
- Split examples into training and held-out evaluation sets before tuning on a larger corpus. Avoid near-duplicates across the split.
- Evaluate against the same questions on both base and tuned models. Track correctness, safe diagnostics, and whether the model asks for missing context.
- Add current documentation retrieval (RAG) for changing Kubernetes/provider commands and product versions. Fine-tuning is not a dependable way to keep fast-changing documentation current.

## Safety and scope

The examples and notebook are for **human-reviewed, defensive operations support**. They teach diagnosis and verification; they do not execute commands against a cluster, deploy changes, or make production decisions. Review generated commands before running them, and require a human approval and normal change controls for any action that changes infrastructure. Do not train on sensitive production telemetry without approval and proper sanitization.

## Useful references

- [Unsloth fine-tuning guide](https://unsloth.ai/docs/get-started/fine-tuning-llms-guide)
- [Unsloth notebook catalog](https://unsloth.ai/docs/get-started/unsloth-notebooks)
- [Unsloth saving to GGUF](https://unsloth.ai/docs/basics/inference-and-deployment/saving-to-gguf)
- [Qwen3-8B base model](https://huggingface.co/Qwen/Qwen3-8B)
- [Unsloth Qwen3-8B checkpoint](https://huggingface.co/unsloth/Qwen3-8B)
- [Ollama Modelfile documentation](https://docs.ollama.com/modelfile)
