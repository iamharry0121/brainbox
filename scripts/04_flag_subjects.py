import pandas as pd
from pathlib import Path
from config import RESULTS_DIR

df = pd.read_csv(filepath_or_buffer=Path(RESULTS_DIR, 'edf_summary.csv'))

rate_mask = df['sampling_rate'] != 160
bad_rate = df[rate_mask]

channel_mask = df['channel_count'] != 64
bad_channels = df[channel_mask]

duration_mask = (df['duration'] > 125.5) | (df['duration'] < 124.5)
bad_duration = df[duration_mask]

event_mask = df['T1'] + df['T2'] != 15
bad_events = df[event_mask]

warned_mask = df['warned']
warned = warned_mask

rest_mask = df['T0'] != 15
bad_rest = df[rest_mask]

#put all the bad ones in one view
problem_mask = rate_mask | channel_mask | duration_mask | event_mask | rest_mask | warned_mask

print(df[problem_mask][['subject', 'run', 'sampling_rate', 'duration', 'T0', 'T1', 'T2', 'warned']].to_string())
