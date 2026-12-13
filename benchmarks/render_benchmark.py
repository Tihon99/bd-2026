import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

import argparse
parser = argparse.ArgumentParser()
parser.add_argument("--results", type=Path, required=True)
parser.add_argument("--out", type=Path, required=True)
args = parser.parse_args()
p = args.results
args.out.mkdir(parents=True, exist_ok=False)
s=pd.read_csv(p/"benchmark_summary.csv").set_index("stage")
e=json.loads((p/"benchmark_environment.json").read_text())
raw=pd.read_csv(p/"benchmark_raw.csv")
title={"read_csv":"Чтение CSV","features":"Признаки","training":"Обучение и оценка",
       "analysis":"Анализ и графики","export":"Экспорт","complete":"Весь измеряемый маршрут"}
fmt=lambda v:f"{v:.2f}".replace(".",",")
ph=s.drop("complete")
fig,ax=plt.subplots(figsize=(8,4),layout="constrained")
bars=ax.barh([title[k] for k in ph.index],ph.median_s,color="#006e65")
ax.invert_yaxis()
ax.set_xlabel("Медиана пяти запусков, с")
ax.set_xlim(0,max(ph.median_s)*1.25)
ax.bar_label(bars,labels=[fmt(v) for v in ph.median_s],padding=4)
ax.spines[["top","right"]].set_visible(False)
fig.savefig(args.out/"benchmark_runtime.png",dpi=160)
plt.close(fig)

biggest=ph.median_s.idxmax()
memory=ph.peak_rss_mb.idxmax()
full=s.loc["complete"]
written=raw.query("stage == 'complete'")
lines=[
"# Время и память аналитического маршрута Meta Kaggle",
"",
"## Условия",
"",
f"- {e['cpu']}, {e['physical_cores']} физических ядер, {e['logical_cores']} логических процессоров, {e['ram_bytes']/2**30:.1f} ГиБ RAM.",
f"- {e['os']}, Python {e['python']}. GPU не использовался.",
"- Библиотеки: "+", ".join(f"{k} {v}" for k,v in e["libraries"].items())+".",
f"- Снимок от 06.11.2026. Семь CSV, всего {sum(e['input_bytes'].values())/1e6:.1f} МБ. Использованы все строки файлов и только нужные столбцы.",
f"- После сборки {e['feature_shape'][0]} строк и {e['feature_shape'][1]} столбцов, {e['featured_competitions']} соревнований Featured.",
"",
"| Входной CSV | МБ на диске | Строк |",
"|---|---:|---:|",
*[f"| {k} | {v/1e6:.2f} | {e['rows'][k]} |" for k,v in e["input_bytes"].items()],
"",
"## Методика",
"",
"Маршрут состоит из сборки признаков, обучения и оценки базовых моделей и LightGBM на пяти групповых разбиениях, сводки по размеру и опыту команд и отчёта о типах и темах соревнований. Когортный анализ, отдельный временной прогноз и сборка PDF в этот маршрут не включены.",
"",
"1. Чтение CSV — pandas.read_csv и получение порций CSV Submissions по миллиону строк.",
"2. Признаки — обработка дат, связи таблиц, агрегация и сборка таблицы команд без времени чтения CSV.",
"3. Обучение и оценка — вызов исходного model_report.summarize: разбиение, обучение, предсказания и метрики. Это время полного шага, отдельно fit не измерялся.",
"4. Анализ и графики — группировки и создание объектов Matplotlib без чтения и сохранения.",
"5. Экспорт — запись CSV, Parquet и PNG. Рендеринг PNG внутри savefig включён в этот этап.",
"",
"На запуск поднимается отдельный процесс Python. Первый запуск прогревочный и хранится в raw CSV отдельно. В сводку вошли пять следующих. ОС-кэш не очищался; прогрев не равнозначен гарантированно холодному чтению. Инициализация импортов записана отдельно. Время — perf_counter, RSS — psutil с номинальным интервалом 25 мс и дополнительными точками на границах этапов. При нагрузке интервал может быть больше, краткие пики могут остаться между отсчётами. Дочерних процессов аналитика в этом маршруте не создаёт; потоки LightGBM входят в RSS процесса. Общий пик измерен по всему маршруту отдельно, не сложением этапов. В raw CSV есть дополнительный пик Windows за жизнь процесса, включая импорты.",
"",
"| Этап | Среднее, с | Медиана, с | SD, с | Пик RSS, МБ | Доля, % |",
"|---|---:|---:|---:|---:|---:|",
*[f"| {title[k]} | "+" | ".join(fmt(v) for v in row)+" |" for k,row in s.iterrows()],
"",
"Доля — среднее отношения времени этапа ко времени всего маршрута за каждый прогон. Небольшой остаток относится к управлению запуском и замерами. МБ десятичные.",
"",
"## Что показывают результаты",
"",
f"- Самый долгий этап по медиане — **{title[biggest].lower()}** ({fmt(ph.loc[biggest,'median_s'])} с). Средняя доля этапа — {fmt(ph.loc[biggest,'time_share_pct'])}%.",
f"- Максимальный отсчёт RSS среди этапов — у этапа **{title[memory].lower()}**. Общий максимум RSS маршрута — {fmt(full.peak_rss_mb)} МБ.",
f"- Полный измеренный маршрут: медиана {fmt(full.median_s)} с, SD {fmt(full.stdev_s)} с. Это разброс пяти запусков на одной машине после прогрева; он не описывает холодный запуск или другую конфигурацию.",
"",
"## Текст для защиты",
"",
f"«Мы пять раз запускали один и тот же маршрут на полном снимке. Медиана составила {fmt(full.median_s)} секунды, максимальный замер памяти — {fmt(full.peak_rss_mb/1000)} ГБ. Больше всего времени занял этап {title[biggest].lower()}. Импорты измеряли отдельно, а сохранение графиков включает рендеринг».",
"",
"Методические ориентиры: benchmarks/README.md в Transport Connectivity задаёт границы этапов и сообщает пиковую память. FDA_bench.py в Flight Delay Analysis отдельно показывает время полного вызова и вычислительного ядра. Наши этапы измерены как вызовы Python с явно описанными границами.",
"",
"## Повторить",
"",
"Из папки study/meta-kaggle, используя окружение проекта с psutil:",
"",
"    python defense-runtime-v8/benchmark.py --data real-data-check/data/raw --out <новая-папка-результатов> --scratch ../../_tmp/<новая-папка-прогонов>",
"",
"Папка out должна существовать, scratch должна быть новой. benchmark.py импортирует модули из соседней папки final-wave7.",
]
(args.out/"benchmark_report.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
