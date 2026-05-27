import os
import time
import numpy as np
import pandas as pd
from pylsl import StreamInlet

try:
    from pylsl import resolve_stream
except ImportError:
    from pylsl import resolve_byprop as resolve_stream


def received_data(queue, save_path):
    while True:
        streams = resolve_stream('type', 'EEG')
        inlet = StreamInlet(streams[0])
        eeg_data = []
        word = queue.get()
        print("time: {}, 开始记录数据: {}".format(time.time(), word))
        if word.startswith("start"):
            while True:
                sample, timestamp = inlet.pull_sample()
                eeg_data.append(sample)
                if not queue.empty():
                    end_word = queue.get()
                    if end_word == "end":
                        break
            eeg_data = np.array(eeg_data)
            print("time: {}, 存储数据: {}, shape: {} ".format(time.time(), word, eeg_data.shape))
            pd.DataFrame(eeg_data).to_csv(
                os.path.join(save_path, "{}.csv".format(word)),
                index=False,
            )
        elif word == "del":
            print("存储脑电程序退出")
            break
