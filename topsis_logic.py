import pandas as pd
import numpy as np

def topsis(input_file, weights, impacts, output_file):
    df = pd.read_csv(input_file)

    if df.shape[1] < 3:
        raise ValueError("Input file must have at least 3 columns")

    data = df.iloc[:, 1:].values.astype(float)

    weights = np.array(weights)
    impacts = np.array(impacts)

    if len(weights) != data.shape[1] or len(impacts) != data.shape[1]:
        raise ValueError("Number of weights/impacts must match number of criteria")

    # Normalization
    norm = data / np.sqrt((data ** 2).sum(axis=0))

    # Weighted normalization
    weighted = norm * weights

    ideal_best = []
    ideal_worst = []

    for i in range(len(impacts)):
        if impacts[i] == '+':
            ideal_best.append(weighted[:, i].max())
            ideal_worst.append(weighted[:, i].min())
        elif impacts[i] == '-':
            ideal_best.append(weighted[:, i].min())
            ideal_worst.append(weighted[:, i].max())
        else:
            raise ValueError("Impacts must be + or -")

    ideal_best = np.array(ideal_best)
    ideal_worst = np.array(ideal_worst)

    dist_best = np.sqrt(((weighted - ideal_best) ** 2).sum(axis=1))
    dist_worst = np.sqrt(((weighted - ideal_worst) ** 2).sum(axis=1))

    scores = dist_worst / (dist_best + dist_worst)

    df["Topsis Score"] = scores
    df["Rank"] = scores.rank(ascending=False)

    df.to_csv(output_file, index=False)