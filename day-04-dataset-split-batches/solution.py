def split_dataset(
    items: list[str], train: float = 0.8, val: float = 0.1
) -> tuple[list[str], list[str], list[str]]:
    # First thing I need to do is validate the inputs. I want to make sure that the train and val values are between 0 and 1, and that they add up to less than 1.
    if (train < 0 or val < 0 or train + val > 1):
        raise ValueError("train and val must not be negative and their sum must be less than 1")

    # Now I need to do some arithmatic to divide the items into train, val, and test data sets.
    n_train = int(len(items) * train)
    n_val = int(len(items) * val)

    # Buckets of data.
    training = items[0:n_train]
    validation = items[n_train: n_train + n_val]
    test = items[n_train + n_val:]

    # Return a tuple as the response.
    return (training, validation, test)

def batch_labels(items: list[str], batch_size: int) -> list[str]:

    # Get total number of items.
    total = len(items);
    batches = []

    if not total:
        return []

    if batch_size < 1:
        raise ValueError("batch size cannot be less than 1.")

    for start in range(0, total, batch_size):
        batches.append(items[start: start + batch_size])

    labels = []
    for number, chunk in enumerate(batches, start=1):
        if len(chunk) == 1:
            label = f"batch {number}/{len(batches)}: {chunk[0]} (1)"

        else:
            label = f"batch {number}/{len(batches)}: {chunk[0]}..{chunk[-1]} ({len(chunk)})"

        labels.append(label)

    return labels
        

    
