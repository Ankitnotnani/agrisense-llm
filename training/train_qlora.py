"""QLoRA fine-tuning of Llama 3.1 8B Instruct on the AgriSense dataset.

Standard, well-trodden Colab T4 path: plain transformers + bitsandbytes 4-bit
(nf4, float16 compute) + peft LoRA + trl SFTTrainer. No Unsloth - its T4
kernels kept leaving bf16 params in the optimizer, which crashes the fp16
GradScaler ("_amp_foreach_non_finite_check_and_unscale_cuda" not implemented
for 'BFloat16').

Safety design:
- T4 has no bf16: model loads in float16, SFTConfig gets fp16=True/bf16=False,
  and right before training every trainable parameter is checked - any bf16
  trainable param is cast to float32, then an assert guarantees none remain.
  A dtype summary of trainable params is printed so the log proves it.
- Version-proof: SFTConfig/SFTTrainer kwargs are filtered against the
  installed signatures (warmup_ratio vs warmup_steps, eval_strategy vs
  evaluation_strategy, tokenizer vs processing_class, dataset_text_field /
  max_seq_length on trainer in old trl vs config in new trl).
- EOS: every training text ends with the tokenizer EOS token.
- Smoke mode: --smoke runs 32 records for a few real steps (actual forward +
  backward + optimizer step) in ~2-3 minutes before the long run.
- Stale agrisense-adapter-ckpt folders from crashed runs are removed first.

Colab usage:
    pip install -q bitsandbytes peft trl accelerate transformers datasets
    python train_qlora.py --smoke                       # pipeline check
    python train_qlora.py --train train.jsonl --val val.jsonl --epochs 1

Hugging Face access: Llama 3.1 is gated - accept the license at
https://huggingface.co/meta-llama/Llama-3.1-8B-Instruct and set HF_TOKEN.
"""
import argparse
import inspect
import json
import os
import shutil

import torch
from datasets import Dataset
from trl import SFTConfig, SFTTrainer

MODEL_ID = "meta-llama/Llama-3.1-8B-Instruct"
LORA_TARGETS = ["q_proj", "k_proj", "v_proj", "o_proj",
                "gate_proj", "up_proj", "down_proj"]


def to_text(rec):
    c = rec["context"]
    ctx = (f"Crop: {c['crop']}\nState: {c['state']}\nSoil type: {c['soil_type']}\n"
           f"Growth stage: {c['growth_stage']}\nWeather: {c['weather']}\nIrrigation: {c['irrigation']}")
    return (
        "You are AgriSense, an agricultural advisory assistant for Indian farmers.\n\n"
        f"FARM CONTEXT:\n{ctx}\n\nFARMER'S QUESTION:\n{rec['question']}\n\nANSWER:\n{rec['answer']}"
    )


def load_jsonl(path, eos_token, limit=None):
    rows = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            rows.append({"text": to_text(json.loads(line)) + eos_token})
            if limit and len(rows) >= limit:
                break
    return Dataset.from_list(rows)


def accepted_params(cls):
    params = inspect.signature(cls.__init__).parameters
    has_var_kw = any(p.kind == inspect.Parameter.VAR_KEYWORD for p in params.values())
    return set(params), has_var_kw


def filter_kwargs(cls, kwargs, renames=None, label=""):
    renames = renames or {}
    params, has_var_kw = accepted_params(cls)
    out, dropped = {}, []
    for k, v in kwargs.items():
        if has_var_kw or k in params:
            out[k] = v
        else:
            alt = renames.get(k)
            if alt and (has_var_kw or alt in params):
                out[alt] = v
            else:
                dropped.append(k)
    if dropped:
        print(f"[compat] {label}: installed version does not accept {dropped} - skipped.")
    return out


def build_sft_config(args, train_len, supports_bf16, smoke):
    eff_batch = 2 * 8  # per-device 2 x grad-accum 8
    steps_per_epoch = max(1, train_len // eff_batch)
    total_steps = max(1, int(steps_per_epoch * args.epochs))

    kwargs = dict(
        per_device_train_batch_size=2,
        gradient_accumulation_steps=8,
        num_train_epochs=args.epochs,
        max_steps=5 if smoke else -1,
        learning_rate=2e-4,
        lr_scheduler_type="cosine",
        warmup_ratio=0.03,                     # old trl
        warmup_steps=max(1, int(0.03 * total_steps)),  # new trl fallback
        logging_steps=1 if smoke else 10,
        eval_strategy="steps",                 # old transformers spelling
        evaluation_strategy="steps",           # new transformers spelling
        eval_steps=5 if smoke else min(50, max(10, total_steps // 4)),
        save_strategy="no" if smoke else "steps",
        save_steps=100,
        fp16=not supports_bf16,
        bf16=supports_bf16,
        optim="paged_adamw_32bit",
        loss_type="nll",  # explicit: never the chunked loss kernels (they need cc>=8.0 for bf16 gemm; T4 is cc7.5)
        use_liger_kernel=False,
        output_dir=args.out + "-ckpt",
        report_to="none",
        seed=42,
        # live on the config in new trl, on the trainer in old trl:
        max_seq_length=args.max_seq,
        max_length=args.max_seq,
        dataset_text_field="text",
        packing=False,
        gradient_checkpointing=True,
    )
    params, has_var_kw = accepted_params(SFTConfig)
    out, dropped = {}, []
    for k, v in kwargs.items():
        if has_var_kw or k in params:
            out[k] = v
        else:
            dropped.append(k)
    if "warmup_ratio" in out and "warmup_steps" in out:
        del out["warmup_steps"]
    if "eval_strategy" in out and "evaluation_strategy" in out:
        del out["evaluation_strategy"]
    if "max_seq_length" in out and "max_length" in out:
        del out["max_length"]
    if dropped:
        print(f"[compat] SFTConfig: skipped unsupported args {dropped}")
    return SFTConfig(**out)


def build_trainer(model, tok, train_ds, val_ds, cfg, max_seq):
    kwargs = dict(
        model=model,
        tokenizer=tok,             # old trl
        processing_class=tok,      # new trl
        train_dataset=train_ds,
        eval_dataset=val_ds,
        dataset_text_field="text",  # old trl trainer-level
        max_seq_length=max_seq,     # old trl trainer-level
        args=cfg,
    )
    out = filter_kwargs(SFTTrainer, kwargs,
                        renames={"tokenizer": "processing_class"},
                        label="SFTTrainer")
    if "tokenizer" in out and "processing_class" in out:
        del out["processing_class"]
    return SFTTrainer(**out)


def fix_and_report_dtypes(model):
    """Cast any bf16 TRAINABLE param to float32, print a dtype summary, assert clean."""
    fixed = 0
    for p in model.parameters():
        if p.requires_grad and p.data.dtype == torch.bfloat16:
            p.data = p.data.to(torch.float32)
            fixed += 1
    summary = {}
    for p in model.parameters():
        if p.requires_grad:
            summary[str(p.data.dtype)] = summary.get(str(p.data.dtype), 0) + 1
    print(f"[dtypes] trainable params by dtype: {summary} (bf16 cast to fp32: {fixed})")
    assert not any(p.data.dtype == torch.bfloat16 for p in model.parameters() if p.requires_grad), \
        "bf16 trainable params remain - would crash the fp16 GradScaler on T4"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--train", default="train.jsonl")
    ap.add_argument("--val", default="val.jsonl")
    ap.add_argument("--max-samples", type=int, default=5000)
    ap.add_argument("--epochs", type=float, default=1.0)
    ap.add_argument("--max-seq", type=int, default=1024,
                    help="Max sequence length. 512 is ~2x faster per step and plenty for "
                         "these short advisory records.")
    ap.add_argument("--out", default="./agrisense-adapter")
    ap.add_argument("--smoke", action="store_true",
                    help="2-3 minute pipeline check: 32 records, a few real steps.")
    args = ap.parse_args()
    if args.smoke:
        args.max_samples = 32
        args.out = "./agrisense-adapter-smoke"

    import trl as _trl
    import transformers as _tf
    import peft as _peft
    print(f"[compat] trl={getattr(_trl, '__version__', '?')} "
          f"transformers={getattr(_tf, '__version__', '?')} "
          f"peft={getattr(_peft, '__version__', '?')} torch={torch.__version__}")

    supports_bf16 = torch.cuda.is_available() and torch.cuda.is_bf16_supported()
    compute_dtype = torch.bfloat16 if supports_bf16 else torch.float16
    print(f"[dtypes] bf16_supported={supports_bf16} -> compute_dtype={compute_dtype}, "
          f"fp16={not supports_bf16} bf16={supports_bf16}")

    for d in (args.out + "-ckpt", "./agrisense-adapter-ckpt"):
        if os.path.isdir(d):
            shutil.rmtree(d)
            print(f"[compat] removed stale checkpoint folder {d}")

    from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
    from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training

    bnb_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_compute_dtype=compute_dtype,
        bnb_4bit_use_double_quant=True,
    )
    model = AutoModelForCausalLM.from_pretrained(
        MODEL_ID,
        quantization_config=bnb_config,
        device_map="auto",
        torch_dtype=compute_dtype,
    )
    model.config.use_cache = False
    model = prepare_model_for_kbit_training(model)  # grad checkpointing + fp32 norms
    model = get_peft_model(model, LoraConfig(
        r=16, lora_alpha=32, lora_dropout=0.05,
        target_modules=LORA_TARGETS, bias="none", task_type="CAUSAL_LM",
    ))
    fix_and_report_dtypes(model)
    model.print_trainable_parameters()

    tok = AutoTokenizer.from_pretrained(MODEL_ID)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token

    eos = tok.eos_token or ""
    train_ds = load_jsonl(args.train, eos, args.max_samples)
    val_ds = load_jsonl(args.val, eos, max(16, min(200, args.max_samples // 10)))
    print(f"train={len(train_ds)} val={len(val_ds)}")
    if not args.smoke:
        print(f"NOTE: training on these {len(train_ds)} real records. "
              f"Report must say 'trained on a {len(train_ds)}-record subset'.")

    eff_steps = max(1, (len(train_ds) // 16) * int(args.epochs))
    print(f"[plan] {len(train_ds)} train records, effective batch 16, seq {args.max_seq}, "
          f"~{eff_steps} optimizer steps. Report must say 'trained on a "
          f"{len(train_ds)}-record subset'.")
    cfg = build_sft_config(args, len(train_ds), supports_bf16, args.smoke)
    trainer = build_trainer(model, tok, train_ds, val_ds, cfg, args.max_seq)
    trainer.train()

    model.save_pretrained(args.out)
    tok.save_pretrained(args.out)

    hist = trainer.state.log_history
    os.makedirs(args.out, exist_ok=True)
    with open(args.out + "/training_log.json", "w") as f:
        json.dump(hist, f, indent=1)
    losses = [(h.get("step"), h.get("loss")) for h in hist if "loss" in h]
    evals = [(h.get("step"), h.get("eval_loss")) for h in hist if "eval_loss" in h]
    print("train loss curve:", losses)
    print("val loss curve:", evals)
    if args.smoke:
        print("SMOKE TEST OK - forward + backward + optimizer steps all ran. "
              "Smoke adapter in ./agrisense-adapter-smoke (throwaway). Now run without --smoke.")
    else:
        print(f"Adapter saved to {args.out}. Paste these REAL numbers into the report.")


if __name__ == "__main__":
    main()
