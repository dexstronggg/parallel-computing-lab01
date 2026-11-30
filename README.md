# Лабораторная работа № 1

## Параллельное умножение матрицы на вектор с использованием MPI в Python

[Отчёт о выполнении лабораторной работы](report.md)

| Параметр | Значение |
|---|---|
| Дисциплина | Параллельные вычисления |
| Студент | Юрьев Илья |
| Группа | ПИН-м-о-26-1 |

## Структура проекта

| Путь | Содержимое |
|---|---|
| [src](src) | Три реализации и модуль измерения времени |
| [data](data) | Контрольная матрица и вектор |
| [scripts](scripts) | Генерация данных, проверка результатов и повторение эксперимента |
| [report](report) | Таблицы измерений и график ускорения |
| [report.md](report.md) | Ход работы, результаты измерений и выводы |
| [defense.md](defense.md) | Ответы на вопросы раздела 10 методички |

## Подготовка

Измерения выполнены на Windows 11 с Python 3.12.4 (64 бита) и Intel MPI. Выполните в PowerShell из корня этой лабораторной:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:Path = "$PWD\.venv\Scripts;$PWD\.venv\Library\bin;$env:Path"
mpiexec -n 2 python -c "from mpi4py import MPI; print(MPI.COMM_WORLD.rank, MPI.get_vendor())"
```

Пакет `impi-rt` устанавливает Intel MPI вместе с `mpiexec.exe` в каталог `.venv\Library\bin`. При проверке оба ранга должны вывести `Intel MPI`. В новом окне PowerShell перейдите в каталог лабораторной и повторите строку с `$env:Path` для уже созданного окружения.

## Контрольный запуск

```text
python src/sequential.py
mpiexec -n 4 python src/parallel_send_recv.py --output Results_point.dat
mpiexec -n 4 python src/parallel_scatterv.py --output Results_collective.dat
python scripts/check.py
```

Последовательная версия пишет в `Results_sequential.dat`. Для параллельных версий имя по умолчанию — `Results_parallel.dat`. Выше им даны разные имена, чтобы можно было сравнить файлы. В каждом выходном файле по одному элементу на строку.

В [data](data) лежит контрольная задача на семь строк. Первое число в `in.dat` задаёт **столбцы**, второе — **строки**. `AData.dat` содержит элементы матрицы по строкам, `xData.dat` — элементы вектора. Пробелы и переводы строк служат разделителями. Свой набор можно подготовить отдельно:

```text
python scripts/generate_data.py --rows 200 --cols 100 --seed 1701 --out data-local
mpiexec -n 4 python src/parallel_scatterv.py --data data-local
```

## Воспроизведение эксперимента

```text
python scripts/benchmark.py
```

Скрипт заново создаёт входы во временной папке, запускает измерения, обновляет [исходные серии](report/measurements.csv), [сводную таблицу](report/summary.csv) и [график](report/speedup.png). Числа в тексте отчёта относятся к описанной там машине и серии измерений.

Проверка для GitHub Actions описана в [check.yml](.github/workflows/check.yml). Она проверяет стиль и запускает все три программы на контрольных входах. Для локальной проверки стиля установите `flake8` и выполните `python -m flake8 src scripts`.
