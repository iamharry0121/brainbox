from config import BASE_DIR, FLAGGED_CSV, SUBJECTS, SEED, VALIDATION_SIZE, N_TEST_GROUPS
import csv
import random
from pathlib import Path
import json

excluded = []

with open(FLAGGED_CSV, mode='r', encoding='utf-8') as file:
    reader = csv.reader(file)

    header = next(reader, None)

    for row in reader:
        if row:
            row[0] = int(row[0].upper().lstrip("S"))
            excluded.append(row[0])

print(f'Excluded {len(excluded)}:', excluded)

final_subjects = [subject for subject in SUBJECTS if subject not in excluded]

if len(SUBJECTS) - len(excluded) != len(final_subjects):
    raise ValueError(f"Final subjects list may be inaccurate.\nThis is the # of subjects in final_subjects: {len(final_subjects)}\nThis is the # of subjects that was expected: {len(SUBJECTS)-len(excluded)}")

print(f'People left: {len(final_subjects)}')


def make_splits(subjects: list, seed: int):
    rng = random.Random(seed)
    subjects_copy = subjects.copy()
    rng.shuffle(subjects_copy)

    validation = subjects_copy[:VALIDATION_SIZE]

    n_test_people = len(subjects_copy) - VALIDATION_SIZE
    base_size, leftover = divmod(n_test_people, N_TEST_GROUPS)

    start = VALIDATION_SIZE
    test_groups = []

    for i in range(N_TEST_GROUPS):
        if i < leftover:
            size = base_size + 1
        else:
            size = base_size

        group = subjects_copy[start:start+size]
        test_groups.append(group)

        start += size

    return validation, test_groups


validation, test_groups = make_splits(final_subjects, SEED)

group_sizes = [len(group) for group in test_groups]
total_assigned = len(validation) + sum(group_sizes)

print(f"Validation size: {len(validation)}")
print(f"Test group sizes: {group_sizes}")
print(f"Total assigned: {total_assigned}")

# check 1: nobody is on two teams, and nobody is missing
all_assigned = validation.copy()
for group in test_groups:
    all_assigned.extend(group)

assigned_set = set(all_assigned)

if len(all_assigned) != len(assigned_set):
    raise ValueError("Check 1 failed: someone is assigned to more than one group")

if assigned_set != set(final_subjects):
    raise ValueError("Check 1 failed: assigned people do not match final_subjects")

# check 2: make sure none of the excluded ppl got into the groups
excluded_set = set(excluded)
overlap = assigned_set & excluded_set

if len(overlap) > 0:
    raise ValueError(f"Check 2 failed: excluded subjects found in splits: {sorted(overlap)}")

# check 3: same seed = same groups
val_repeat, test_repeat = make_splits(final_subjects, SEED)

if validation != val_repeat or test_groups != test_repeat:
    raise ValueError("Check 3 failed: running with the same seed gave different splits")

# check 4: a different seed gives different groups
other_seed = SEED + 1
val_other, test_other = make_splits(final_subjects, other_seed)

if validation == val_other and test_groups == test_other:
    raise ValueError("Check 4 failed: a different seed gave the exact same splits")

print("All checks passed.")

splits_data = {
    "seed": SEED,
    "excluded": excluded,
    "validation": validation,
    "test_groups": test_groups,
}

splits_path = Path(BASE_DIR, 'splits.json')

with open(splits_path, mode='w', encoding='utf-8') as file:
    json.dump(splits_data, file, indent=2)

print(f"Saved splits to {splits_path}")
