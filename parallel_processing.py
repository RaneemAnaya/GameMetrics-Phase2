"""
GameMetrics - Phase 2
Parallel Data Processing

Student: Raneem Rami Hasan Anaya
Student ID: 202410465
"""

import pandas as pd
import numpy as np
import time
from concurrent.futures import ThreadPoolExecutor


def process_chunk(chunk):
    """Process one portion of the video game dataset."""

    return {
        "rows": len(chunk),
        "sales": chunk["Global_Sales"].sum(),
        "missing": chunk.isnull().sum().sum()
    }


def sequential_processing(chunks):
    """Process dataset chunks sequentially."""

    results = []

    for chunk in chunks:
        results.append(process_chunk(chunk))

    return results


def parallel_processing(chunks):
    """Process dataset chunks using multiple threads."""

    with ThreadPoolExecutor(max_workers=4) as executor:
        results = list(executor.map(process_chunk, chunks))

    return results


if __name__ == "__main__":

    df = pd.read_csv("Video_Game_Sales.csv")

    # Divide the dataset into four DataFrame chunks
    indices = np.array_split(np.arange(len(df)), 4)
    chunks = [df.iloc[index].copy() for index in indices]

    # Sequential execution
    start = time.perf_counter()
    sequential_results = sequential_processing(chunks)
    sequential_time = time.perf_counter() - start

    # Parallel execution
    start = time.perf_counter()
    parallel_results = parallel_processing(chunks)
    parallel_time = time.perf_counter() - start

    print("Sequential Processing")
    print("Results:", sequential_results)
    print("Time:", round(sequential_time, 5), "seconds")

    print("\nParallel Processing")
    print("Results:", parallel_results)
    print("Time:", round(parallel_time, 5), "seconds")

    print("\nPerformance Comparison")
    print("Sequential:", round(sequential_time, 5), "seconds")
    print("Parallel:", round(parallel_time, 5), "seconds")
