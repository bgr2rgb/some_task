# some_task
Steps on rendering a new camera path from sequence of images via gaussian splatting

# VIPE + Gsplat Setup Guide

Quick setup guide for running VIPE and Gsplat

## 1. Prepare Video

VIPE works with video streams or plain frames. Downsample and convert to video to ease network transfer and processing:

```bash
cd zavod70-20260109T152000Z-1-001/zavod70
ffmpeg -framerate 3 -pattern_type glob -i 'dji_*.jpg' \
  -vf "scale=iw/2:ih/2" \
  -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p \
  ../zavod_half_3fps.mp4
```

## 2. Initial Setup

Connect to your instance and install utilities:

```bash
cd /workspace
apt update && apt install nano zip tmux
```

### Install Conda

```bash
wget https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh
bash Miniconda3-latest-Linux-x86_64.sh -b -p /workspace/miniconda3
/workspace/miniconda3/bin/conda init bash
source ~/.bashrc
```

## 3. VIPE Setup

Clone and configure VIPE:

```bash
git clone https://github.com/nv-tlabs/vipe.git && cd vipe
```

**Important:** Change Python version to 3.11 in `envs/base.yaml` (there was an issue with default 3.10)

### Install dependencies

```bash
conda env create -f envs/base.yml
conda activate vipe
pip install -r envs/requirements.txt --extra-index-url https://download.pytorch.org/whl/cu128
pip install --no-build-isolation -e .
```

### Process video

```bash
vipe infer inputs/zavod_half.mp4 --output vipe_results_half
```

### Convert to COLMAP format

```bash
python scripts/vipe_to_colmap.py vipe_results_half
```

## 4. Gsplat Setup

Create Python virtual environment and install Gsplat:

```bash
python -m venv p311 && . p311/bin/activate
pip install git+https://github.com/nerfstudio-project/gsplat.git
git clone https://github.com/nerfstudio-project/gsplat.git && cd gsplat
```

### Install PyTorch

```bash
pip install torch==2.4.1 torchvision==0.19.1 --index-url https://download.pytorch.org/whl/cu124
```

### Install additional dependencies

```bash
git clone https://github.com/rahul-goel/fused-ssim && cd fused-ssim && python setup.py install
cd ..
git clone https://github.com/rahul-goel/fused-bilagrid && cd fused-bilagrid && python setup.py install
cd ..
pip install -r examples/requirements.txt
```

## 5. Prepare COLMAP Data

Fit COLMAP structure to match what Gsplat expects:

```bash
cd vipe_results_half_colmap
mkdir -p sparse/0
mv *.txt sparse/0/.
```

### Install and run COLMAP

```bash
conda config --add channels conda-forge
conda install colmap
```

**Important:** In `sparse/0/images.txt`, replace `'images/'` with `''` (use nano or a script)

### Convert to binary format

```bash
colmap model_converter \
  --input_path sparse/0 \
  --output_path sparse/0 \
  --output_type BIN
```

## 6. Train Gaussian Splatting

```bash
cd gsplat/examples
sh train.sh
```

### Launch viewer and export video

```bash
python simple_viewer.py \
  --ckpt result_zavod_4x2x/ckpts/ckpt_6999_rank0.pt \
  --output_dir result_zavod_4x2x/ \
  --port 20540
```

---

