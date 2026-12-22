import pandas as pd
from pathlib import Path
from config import RESULTS_DIR

df = pd.read_csv(filepath_or_buffer=Path(RESULTS_DIR, 'edf_summary.csv'))

rate_mask = df['sampling_rate'] != 160
bad_rate = df[rate_mask]

channel_mask = df['channel_count'] != 64
bad_channels = df[channel_mask]

duration_mask = (df['duration'] > 126) | (df['duration'] < 122)
bad_duration = df[duration_mask]

event_mask = df['T1'] + df['T2'] != 15
bad_events = df[event_mask]

warned_mask = df['warned']
bad_warned = df[warned_mask]

rest_mask = df['T0'] != 15
bad_rest = df[rest_mask]

#put all the bad ones in one view
problem_mask = rate_mask | channel_mask | duration_mask | event_mask | rest_mask | warned_mask

print(df[problem_mask][['subject', 'run', 'sampling_rate', 'duration', 'T0', 'T1', 'T2', 'warned']].to_string())

#per-rule summary
print('bad rate', len(bad_rate), bad_rate['subject'].unique())
print('bad channels', len(bad_channels), bad_channels['subject'].unique())
print('bad duration', len(bad_duration), bad_duration['subject'].unique())
print('bad events', len(bad_events), bad_events['subject'].unique())
print('bad rest', len(bad_rest), bad_rest['subject'].unique())
print('bad warned', len(bad_warned), bad_warned['subject'].unique())


flagged_subjects = df.loc[problem_mask, 'subject'].unique()
print(flagged_subjects)
print('People left:',int(df['subject'].nunique())-int(len(flagged_subjects)))

rows = []
for subject in flagged_subjects:
    subject_bad_runs = df[problem_mask & (df['subject'] == subject)]
    failed_runs = len(subject_bad_runs)

    rules = []
    if subject in bad_rate['subject'].values:
        rules.append('bad_rate')
    if subject in bad_channels['subject'].values:
        rules.append('bad_channels')
    if subject in bad_duration['subject'].values:
        rules.append('bad_duration')
    if subject in bad_events['subject'].values:
        rules.append('bad_events')
    if subject in bad_rest['subject'].values:
        rules.append('bad_rest')
    if subject in bad_warned['subject'].values:
        rules.append('bad_warned')

    rows.append({
        'subject': subject,
        'failed_runs': failed_runs,
        'rules': ', '.join(rules)
    })

flagged_df = pd.DataFrame(rows)
flagged_df.to_csv(Path(RESULTS_DIR, 'flagged_subjects.csv'), index=False)

print(flagged_df)