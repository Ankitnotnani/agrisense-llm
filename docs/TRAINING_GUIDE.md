# AgriSense-LLM: Training Guide (Beginner, Step-by-Step)

**Project:** AgriSense-LLM | **Kya karenge:** Llama 3.1 8B ko free Google Colab GPU par QLoRA se fine-tune karna, aur trained adapter ko app mein lagana.
**Total time:** lagbhag 2-3 ghante (zyada tar time Colab khud train karega, tum bas wait karoge).

---

## Part 1: Training dataset kahan se aata hai?

Dataset internet se download nahi hota. **Tumhara repo khud dataset banata hai.**

- Repo mein `dataset/generate_dataset.py` script hai. Ye template-based **derived synthetic instruction data** banati hai: 25 crops x 20 states x 10 soil types x 10 growth stages x 5 weather x 5 irrigation x 10 intents = 5,00,000 combinations tak.
- Har record = ek farmer scenario + farmer-style question + safe, source-attributed advisory answer (JSONL format: `context`, `question`, `answer`).
- Script dedup (duplicate hatana), safety filter (koi exact pesticide dose nahi) aur 80/10/10 split bhi karti hai: `train.jsonl`, `val.jsonl`, `test.jsonl`.
- **Repo mein already 2,000 records ka ready sample hai:** `dataset/sample/` folder (`train.jsonl`, `val.jsonl`, `test.jsonl`). Isi se training hogi - kuch banana nahi hai.

**Report ke liye honest baat:** ye data synthetic hai, expert-validated nahi. Report mein aise hi likhna: "derived synthetic instruction dataset" aur "trained on a 1,600-record subset". Poora 500K train karne ka claim kabhi nahi karna.

(Agar fresh data generate karna ho: project folder mein `python dataset/generate_dataset.py --n 20000 --seed 42 --out dataset/out  # ye naya 20K banayega` - ye bhi theek hai, par zaroori nahi.)

---

## Part 2: Colab par training (ek-ek step)

### Step 0: Hugging Face ka setup (one-time, ~10 min)

1. https://huggingface.co/join par free account banao (apna Gmail use kar sakte ho).
2. https://huggingface.co/meta-llama/Llama-3.1-8B-Instruct kholo aur **license accept** karo (form mein naam/org bharo, submit). Approval aksar turant - 1 ghante mein aa jata hai.
3. https://huggingface.co/settings/tokens par jao > **Create new token** > naam kuch bhi (jaise `colab`) > type "Read" > Create. Token copy karke Notepad mein save kar lo (`hf_...` se shuru hota hai).

### Step 1: Colab notebook kholo (2 min)

1. https://colab.research.google.com kholo (apne Gmail se sign in).
2. **File > Upload notebook** > repo se `training/AgriSense_QLoRA_Colab.ipynb` choose karo > Open.

### Step 2: GPU on karo (1 min)

1. Upar menu: **Runtime > Change runtime type**.
2. "Hardware accelerator" mein **T4 GPU** select karo > **Save**.

### Step 3: Files upload karo (5-10 min, internet speed par)

1. Left side par **folder icon** (Files) dabao.
2. Upload icon (page with up-arrow) dabao aur repo se ye 3 files upload karo:
   - `dataset/sample/train.jsonl`
   - `dataset/sample/val.jsonl`
   - `training/train_qlora.py`
3. Dhyan rahe: Colab files sirf tab tak rakhta hai jab tak session chalu hai - har naye session mein dobara upload karna padta hai.

### Step 4: Cells run karo (training ~30-60 min)

1. Upar se neeche har cell ke left **play button** dabao (ya **Runtime > Run all**).
2. Pehla cell libraries install karega (~5 min).
3. Dusra cell HF token maangega - Notepad wala token paste karke Enter dabao.
4. `train_qlora.py` wala cell training shuru karega: **1,600 records (train split), 1 epoch**. Free T4 par ye lagbhag **30-60 min** leta hai. Screen par loss girta hua dikhega.
5. Tab band mat karna; laptop sleep par mat jaane dena (warna session kat sakta hai).

### Step 5: Result save karo (5 min)

1. Aakhri cell chalne par `agrisense-adapter.zip` ban jayega.
2. Left Files panel mein `agrisense-adapter.zip` par **right-click > Download**. Ye tumhara trained adapter hai.
3. Cell output mein **train loss aur val loss** ke real numbers print honge - screenshot le lo ya copy kar lo. **Yehi real numbers report mein paste karne hain.**

---

## Part 3: Adapter ko app mein kaise lagana hai?

Code pehle se ready hai. Bas backend ko batana hai ki adapter kahan hai:

1. Download kiya hua `agrisense-adapter.zip` unzip karo. Folder `agrisense-adapter` ko project ke `backend/` folder ke andar rakho.
2. Backend folder mein terminal kholo aur ye chalao (Windows CMD):

   ```
   set MODEL_PROVIDER=hf
   set HF_ADAPTER_PATH=./agrisense-adapter
   uvicorn app.main:app --port 8000
   ```

3. Ab dashboard mein M2 aur M4 buttons unlock ho jayenge (pehle "adapter not loaded" tha).

**Ek seedhi honest baat:** Llama 3.1 8B fine-tuned model chalane ke liye GPU chahiye. Tumhare normal laptop par `MODEL_PROVIDER=hf` bahut slow hoga ya memory error dega - ye normal hai, code ki galti nahi. Isliye demo ke liye **M3 (Base + RAG, Ollama/Groq)** hi use karo, aur trained adapter + real loss numbers ko report mein dikhao: "fine-tuning done on Colab, adapter trained, real loss curve ye rahi". M2/M4 tab unlock hote hain jab GPU machine ho.

---

## Part 4: Colab error aaye to kya karein

| Error / Problem | Matlab | Fix |
|---|---|---|
| "No GPU available" / training bahut slow | GPU on nahi hai | Runtime > Change runtime type > T4 GPU > Save, phir Runtime > Restart and run all |
| CUDA out of memory | T4 ki 16GB memory bhar gayi | Runtime > Restart. Cell 4 mein `--max-samples 1000` karo |
| 401 / "gated repo" / access denied Llama | HF license approve nahi hui ya token galat | Step 0 dobara karo: license accept + naya token banao, cell 2 mein sahi paste karo |
| Session disconnect / "runtime disconnected" | Free Colab idle ya time limit par kat jata hai | Dobara connect karo, files dobara upload karo, phir se run karo. Chhota sample (1,600 records) isliye rakho taaki ek session mein ho jaye |
| `pip install` / unsloth error | Library version clash | Runtime > Restart and run all (aksar theek ho jata hai) |
| Disk space full | Colab ka storage bhar gaya | Files panel mein purani files delete karo, `--max-samples 1000` use karo |

---

## Cheat sheet (sirf commands)

```
# (Optional) fresh dataset banana ho to:
python dataset/generate_dataset.py --n 20000 --seed 42 --out dataset/out  # ye naya 20K banayega

# Colab notebook cell 4 (training):
python train_qlora.py --train train.jsonl --val val.jsonl --epochs 1

# Backend adapter ke saath (GPU machine par):
set MODEL_PROVIDER=hf
set HF_ADAPTER_PATH=./agrisense-adapter
uvicorn app.main:app --port 8000
```

**Yaad rakhne wali 3 baatein:**
1. Report mein sirf wahi loss numbers likhna jo Colab ne actually print kiye.
2. Hamesha likhna "trained on a 1,600-record subset" - 500K ka claim nahi.
3. Demo M3 par do; M2/M4 GPU machine ke liye hain.
