"""
CRAIC2026 脑机算法任务 - SSVEP 8类离线分类
用法: python offline_classify.py --data_dir ./competition_data --output results.txt
"""
import os
import sys
import argparse
import numpy as np
import pandas as pd
from scipy.signal import resample
import model


def load_data_csv(filepath):
    """加载CSV格式的EEG数据，返回 (n_channels, n_samples)"""
    df = pd.read_csv(filepath)
    data = df.to_numpy()
    if data.shape[1] > data.shape[0]:
        return data
    return data.T


def load_data_mat(filepath):
    """加载MAT格式的EEG数据"""
    from scipy.io import loadmat
    mat = loadmat(filepath)
    for key in mat:
        if not key.startswith('_'):
            data = mat[key]
            if isinstance(data, np.ndarray) and data.ndim >= 2:
                return data
    return None


def preprocess(eeg, original_fs=500, target_fs=250):
    """预处理: 重采样到目标采样率"""
    if original_fs == target_fs:
        return eeg
    n_channels, n_samples = eeg.shape
    target_samples = int(n_samples * target_fs / original_fs)
    return model.resample_eeg_data(eeg, target_samples)


def classify_trials(data_dir, output_file, fs=500, target_fs=250,
                    freqs=None, phases=None, n_channels=8):
    if freqs is None:
        freqs = [8, 9, 10, 11, 12, 13, 14, 15]
    if phases is None:
        phases = [0, 0.15, 0.3, 0.45, 0.60, 0.75, 0.9, 0]

    classifier = model.SSVEPClassifier(
        fs=target_fs, num_harmonics=5, num_subbands=5,
        target_freqs=freqs, target_phases=phases, n_components=1
    )

    results = []
    trial_files = sorted([f for f in os.listdir(data_dir)
                          if f.endswith('.csv') or f.endswith('.mat')])

    if not trial_files:
        all_csv = [f for f in os.listdir(data_dir) if f.endswith('.csv')]
        if len(all_csv) == 1:
            print(f"发现单个数据文件: {all_csv[0]}，尝试按trial分段处理...")
            filepath = os.path.join(data_dir, all_csv[0])
            data = load_data_csv(filepath)
            if data.shape[0] > n_channels:
                data = data[:n_channels, :]
            data = preprocess(data, fs, target_fs)
            trial_len = target_fs * 4
            n_trials = data.shape[1] // trial_len
            for i in range(n_trials):
                segment = data[:, i * trial_len:(i + 1) * trial_len]
                pred = classifier.classify(segment)
                results.append(pred - 1)
                print(f"  Trial {i+1}/{n_trials}: class {pred-1}")
        else:
            print("未找到数据文件!")
            return
    else:
        print(f"发现 {len(trial_files)} 个trial文件")
        for idx, fname in enumerate(trial_files):
            filepath = os.path.join(data_dir, fname)
            if fname.endswith('.csv'):
                data = load_data_csv(filepath)
            else:
                data = load_data_mat(filepath)

            if data is None:
                print(f"  跳过 {fname}: 无法加载")
                continue

            if data.shape[0] > n_channels:
                data = data[:n_channels, :]

            data = preprocess(data, fs, target_fs)
            pred = classifier.classify(data)
            results.append(pred - 1)
            print(f"  [{idx+1}/{len(trial_files)}] {fname} -> class {pred-1}")

    with open(output_file, 'w') as f:
        for r in results:
            f.write(f"{r}\n")

    print(f"\n分类完成! 共 {len(results)} 个trial")
    print(f"结果已保存到: {output_file}")
    return results


def evaluate(results_file, labels_file):
    """评估准确率（如果有标签）"""
    results = np.loadtxt(results_file, dtype=int)
    labels = np.loadtxt(labels_file, dtype=int)
    acc = np.mean(results == labels)
    print(f"准确率: {acc*100:.2f}% ({np.sum(results==labels)}/{len(labels)})")
    return acc


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='SSVEP 8类离线分类')
    parser.add_argument('--data_dir', type=str, default='./competition_data',
                        help='数据文件夹路径')
    parser.add_argument('--output', type=str, default='results.txt',
                        help='输出结果文件')
    parser.add_argument('--fs', type=int, default=500,
                        help='原始采样率 (Hz)')
    parser.add_argument('--labels', type=str, default=None,
                        help='标签文件路径（用于评估准确率）')
    parser.add_argument('--freqs', type=str, default=None,
                        help='目标频率，逗号分隔，如 8,9,10,11,12,13,14,15')
    parser.add_argument('--phases', type=str, default=None,
                        help='目标相位，逗号分隔')
    args = parser.parse_args()

    freqs = None
    phases = None
    if args.freqs:
        freqs = [float(x) for x in args.freqs.split(',')]
    if args.phases:
        phases = [float(x) for x in args.phases.split(',')]

    if not os.path.exists(args.data_dir):
        print(f"错误: 数据目录 {args.data_dir} 不存在")
        sys.exit(1)

    results = classify_trials(args.data_dir, args.output, fs=args.fs,
                              freqs=freqs, phases=phases)

    if args.labels and os.path.exists(args.labels):
        evaluate(args.output, args.labels)
