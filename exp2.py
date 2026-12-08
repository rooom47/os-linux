import time
import numpy as np

N = 8192  # если памяти не хватает, ставим 4096

# одномерный массив, элемент (i, j) лежит в a[i*N + j]
flat = np.arange(N * N, dtype=np.int32)
a = flat.reshape(N, N)  # просто другой взгляд на тот же массив, копии нет


def sum_rows():
    total = 0
    for i in range(N):
        total += int(a[i, :].sum())  # элементы идут подряд в памяти
    return total


def sum_cols():
    total = 0
    for j in range(N):
        total += int(a[:, j].sum())  # каждый следующий элемент через N*4 байт
    return total


times_rows, times_cols = [], []
for run in range(3):
    t0 = time.perf_counter()
    s_rows = sum_rows()
    t1 = time.perf_counter()
    s_cols = sum_cols()
    t2 = time.perf_counter()
    times_rows.append((t1 - t0) * 1000)
    times_cols.append((t2 - t1) * 1000)
    print(f"запуск {run + 1}: по строкам {times_rows[-1]:.1f} мс, "
          f"по столбцам {times_cols[-1]:.1f} мс")
    print(f"  суммы: {s_rows} и {s_cols}, совпали: {s_rows == s_cols}")

avg_r = sum(times_rows) / 3
avg_c = sum(times_cols) / 3
print(f"\nN = {N}")
print(f"По строкам (среднее):  {avg_r:.1f} мс")
print(f"По столбцам (среднее): {avg_c:.1f} мс")
print(f"Во сколько раз медленнее: {avg_c / avg_r:.2f}")
