"""Download the public MiniLM ONNX encoder and tokenizer into the local cache."""
from pathlib import Path
from urllib.request import urlretrieve

DEST = Path(".cache/minilm")
BASE = "https://huggingface.co/Xenova/all-MiniLM-L6-v2/resolve/main/"
FILES = {"model.onnx": "onnx/model_quantized.onnx", "tokenizer.json": "tokenizer.json"}

def main():
    DEST.mkdir(parents=True, exist_ok=True)
    for name, remote in FILES.items():
        target = DEST / name
        if target.exists() and target.stat().st_size > 1000:
            print(f"Already present: {target}")
            continue
        tmp = target.with_suffix(target.suffix + ".part")
        print(f"Downloading {name}...")
        urlretrieve(BASE + remote, tmp)
        tmp.replace(target)
    print("Embedding model ready.")

if __name__ == "__main__":
    main()
