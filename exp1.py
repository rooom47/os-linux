import mmap
import time

PAGE = mmap.PAGESIZE
SIZE = 256 * 1024 * 1024  # 256 мебибайт

_prev_faults = None


def read_vm():
    vals = {}
    with open("/proc/self/status") as f:
        for line in f:
            if line.startswith(("VmSize:", "VmRSS:")):
                key, val = line.split(":")
                vals[key] = int(val.split()[0])
    return vals["VmSize"], vals["VmRSS"]


def read_minor_faults():
    with open("/proc/self/stat") as f:
        text = f.read()
    # имя процесса в скобках может содержать пробелы, поэтому режем по последней скобке
    tail = text[text.rfind(")") + 1:]
    return int(tail.split()[7])


def print_mem(label):
    global _prev_faults
    vm, rss = read_vm()
    faults = read_minor_faults()
    delta = "—" if _prev_faults is None else faults - _prev_faults
    _prev_faults = faults
    print(f"[{label}] VmSize={vm / 1024:.1f} МиБ  RSS={rss / 1024:.1f} МиБ  "
          f"minor faults={faults}  прирост={delta}")


print(f"Размер страницы: {PAGE} байт")
print(f"Страниц в блоке: {SIZE // PAGE}")

print_mem("начало")

# просим у ос анонимный блок, но сами в него пока вообще не лезем
m = mmap.mmap(-1, SIZE, flags=mmap.MAP_PRIVATE | mmap.MAP_ANONYMOUS,
              prot=mmap.PROT_READ | mmap.PROT_WRITE)
print_mem("после выделения")

# первое чтение: по одному байту с каждой страницы
s = 0
t0 = time.perf_counter()
for i in range(0, SIZE, PAGE):
    s += m[i]
t1 = time.perf_counter()
print(f"контрольная сумма = {s}, время обхода = {(t1 - t0) * 1000:.2f} мс")
print_mem("после первого чтения")

# первая запись: тут ос уже должна выдавать настоящие страницы
t0 = time.perf_counter()
for i in range(0, SIZE, PAGE):
    m[i] = 1
t1 = time.perf_counter()
print(f"время первой записи = {(t1 - t0) * 1000:.2f} мс")
print_mem("после первой записи")

# повторная запись в те же места, страницы уже есть
t0 = time.perf_counter()
for i in range(0, SIZE, PAGE):
    m[i] = 2
t1 = time.perf_counter()
print(f"время повторной записи = {(t1 - t0) * 1000:.2f} мс")
print_mem("после повторной записи")

# проверяем, что реально записалось именно 2
last = ((SIZE - 1) // PAGE) * PAGE
for pos in (0, PAGE, 2 * PAGE, last):
    print(f"m[{pos}] = {m[pos]}")
    assert m[pos] == 2

m.close()
print_mem("после освобождения")
