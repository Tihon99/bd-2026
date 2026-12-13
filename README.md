# Анализ соревнований и сообщества Kaggle

Проект изучает динамику и темы соревнований, возврат участников, просмотры ноутбуков, результаты команд и прогноз попадания в верхние 10% итогового рейтинга.

- [Отчёт для офлайн-чтения](reports/final/report.pdf)
- [Актуальные слайды для защиты](reports/defense/Meta_Kaggle_Defense.pdf)
- [Демокомплект и инструкция](distribution/README.md)
- [Эксперименты по времени, памяти и масштабированию](benchmarks/README.md)
- [Статья о проекте](docs/ARTICLE.md)
- [Обзор связанных работ](docs/RELATED_WORK.md)
- [Методика отбора и тематической разметки](docs/COMPETITION_FINDINGS.md)
- [Итоговые таблицы и графики](reports/final/)

## Воспроизведение

Python 3.10 или новее. Установите пакет командой `python -m pip install .`. Подготовьте CSV по [инструкции](data/README.md). Запускайте команды из корня репозитория и выбирайте новую папку для каждого прогона.

```bash
python -m src.competition_report --data data/raw --out output --snapshot 2026-11-06
python -m src.build_dataset --data data/raw --out output/teams.parquet
python -m src.team_report --dataset output/teams.parquet --out output
python -m src.model_report --dataset output/teams.parquet --out output
python -m src.community_report --data data/raw --out output --snapshot 2026-11-06
python -m src.temporal_report --data data/raw --out output --snapshot 2026-11-06 --cutoff 2024-01-01
python scripts/render_review.py --results output
python -m unittest discover -s tests -v
```

Даты и текст PDF рассчитаны на опубликованный срез от 6 ноября 2026 года. При анализе другого среза укажите его дату в командах и обновите текстовые пояснения в генераторе до публикации PDF. Автотестам достаточно синтетических примеров из `tests/fixtures`. Собрать wheel без установки зависимостей проекта можно командой `python -m pip wheel --no-deps .`. Ноутбуки сохранены как история исследования.

## Как читать результаты

- Возврат — вступление в команду другого соревнования в течение 180 дней. В расчёт входят пользователи, для которых полностью наблюдается это окно.
- Популярность ноутбуков — медианы накопленных просмотров и голосов по возрасту публикации. Анализ датасетов требует `Datasets.csv`; в проверенной локальной выгрузке этого файла нет. При наличии он должен содержать `CreationDate`, `TotalViews` и `TotalVotes`.
- Временная оценка использует только число посылок за первые семь дней. Она ретроспективная: команды отобраны по наличию итогового места и связаны с посылками по идентификатору команды в выгрузке. Результат ограничен этой группой, а эффект объединения команд отдельно не измерялся.

Пересборка презентации из сохранённых результатов: `python scripts/render_defense.py --out defense-new.pdf`.
