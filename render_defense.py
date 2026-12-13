from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import pandas as pd
from textwrap import fill

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "reports/final"
BENCHMARK = ROOT / "benchmarks/results"
INK, TEAL, MUTED, LIGHT = "#132739", "#006e65", "#435768", "#e7f2ef"
plt.rcParams.update({"font.family":"DejaVu Sans", "axes.spines.top":False,
                     "axes.spines.right":False, "text.color":INK})
N = 0


def slide(title, section, subtitle=""):
    global N
    N += 1
    fig = plt.figure(figsize=(13.33, 7.5), facecolor="#fafcfb")
    fig.text(.065,.925,section.upper(), color=TEAL, weight="bold", fontsize=13)
    fig.text(.065,.86,title,weight="bold",fontsize=30,va="top")
    if subtitle:
        fig.text(.065,.755,subtitle,fontsize=15,color=MUTED,va="top")
    fig.text(.065,.045,"META KAGGLE   /   СНИМОК 06.11.2026",fontsize=9,color=MUTED)
    fig.text(.935,.045,f"{N:02d}",ha="right",fontsize=10,color=MUTED)
    return fig


def rows(fig, items, start=.68, gap=.15, width=82):
    for i,(name,body) in enumerate(items):
        y=start-i*gap
        fig.text(.075,y,name,va="top",fontsize=19,weight="bold",color=TEAL)
        fig.text(.075,y-.055,fill(body,width),va="top",fontsize=16,linespacing=1.35)


def note(fig, text, y=.12):
    fig.text(.07,y,fill(text,115),fontsize=12,color=MUTED,va="top",linespacing=1.25)


def save(pdf, fig):
    pdf.savefig(fig)
    plt.close(fig)


def bars(fig, labels, vals, rect, xlabel, decimals=0, xmax=None):
    ax=fig.add_axes(rect)
    b=ax.barh(labels,vals,color=TEAL,height=.6)
    ax.invert_yaxis()
    ax.set_xlabel(xlabel,fontsize=13)
    ax.tick_params(labelsize=12)
    ax.set_xlim(0,xmax or max(vals)*1.24)
    ax.grid(axis="x",alpha=.22)
    ax.set_axisbelow(True)
    ax.bar_label(b,labels=[f"{v:.{decimals}f}".replace(".",",") for v in vals],padding=6,fontsize=14)
    return ax


def source(fig, y, label, url):
    fig.text(.075,y,label,fontsize=12,color=TEAL,url=url)


def main(output):
    with PdfPages(output, metadata={"Title":"Соревнования и сообщество Kaggle"}) as pdf:
        f=slide("Соревнования и сообщество Kaggle","")
        f.text(.07,.62,"Что можно узнать о результате команды\nпо активности первой недели?",fontsize=32,weight="bold",linespacing=1.35)
        f.text(.07,.28,"Анализ соревнований, возврата участников\nи популярности публичных ноутбуков",fontsize=21,color=MUTED,linespacing=1.4)
        f.text(.07,.17,"Дубровин Тихон · Крехов Данил · Цибиров Михаил\nГруппа 5040102/60201",fontsize=15,color=MUTED)
        save(pdf,f)

        f=slide("Четыре вопроса к данным","Цель и задачи",
                "Цель — выявить закономерности участия и оценить, что ранние посылки говорят об итоговом месте.")
        rows(f,[("Соревнования","Как меняются типы и темы запусков?"),
                ("Сообщество","Кто возвращается за 180 дней и как различаются просмотры ноутбуков?"),
                ("Команды","Как размер команды связан с попаданием в верхние 10% рейтинга?"),
                ("Прогноз","Помогает ли число посылок первой недели выделить будущих лидеров?")],gap=.135)
        note(f,"Посылка — отправленное решение. Приватный рейтинг — итоговый рейтинг по скрытой части контрольных данных.",.12)
        save(pdf,f)

        f=slide("Как наш анализ связан с предыдущими работами","Обзор исследований")
        items = [
            ("Kaggle Chronicles · препринт, 2025",
             "Темы обсуждений: BERTopic на форумах 418 призовых соревнований. У нас объект другой: темы самих задач по тегам 706 соревнований.",
             "https://arxiv.org/abs/2511.06304v2"),
            ("An Exploratory Study · IEEE Big Data",
             "Динамика тем, посылки и показатели команд за 2010–2024 годы. Мы отдельно проверяем ранжирование по посылкам первой недели на более поздних стартах.",
             "https://ieeexplore.ieee.org/document/11401785"),
            ("Варламов и соавторы · анализ датасетов и соревнований",
             "Категории, размеры команд и выбросы в объёме датасетов. У нас размер команды сопоставляется с долей попаданий в топ-10%.",
             None),
        ]
        for i,(name,body,url) in enumerate(items):
            y=.72-i*.19
            f.text(.075,y,name,va="top",fontsize=17,weight="bold",color=TEAL,url=url)
            f.text(.075,y-.045,fill(body,104),va="top",fontsize=14,linespacing=1.35)
        source(f,.15,"[1] Kaggle Chronicles · arXiv:2511.06304","https://arxiv.org/abs/2511.06304v2")
        source(f,.108,"[2] IEEE Xplore · документ 11401785","https://ieeexplore.ieee.org/document/11401785")
        f.text(.075,.073,"[3] Варламов и соавторы · «Анализ дата сетов и соревнований сайта Kaggle.com»",fontsize=10,color=MUTED)
        save(pdf,f)

        f=slide("Как связаны таблицы Meta Kaggle","Модель данных",
                "Стрелка идёт от первичного ключа к внешнему. Каждая связь на схеме — «один ко многим».")
        ax=f.add_axes([.055,.16,.89,.54],xlim=(0,12),ylim=(0,6))
        ax.axis("off")
        def entity(x,y,name,fields):
            ax.text(x,y,name+"\n"+fields,va="center",ha="center",fontsize=11,
                    linespacing=1.35,bbox=dict(boxstyle="round,pad=.6",fc=LIGHT,ec=TEAL))
        def link(x,y,x2,y2):
            ax.annotate("",xy=(x2,y2),xytext=(x,y),
                        arrowprops=dict(arrowstyle="->",color=TEAL,lw=1.6))
        entity(1.35,4.35,"Competitions","Id · тип · даты")
        entity(5.5,4.35,"Teams","Id · CompetitionId · место")
        entity(10.3,4.35,"Submissions","TeamId · дата посылки")
        entity(1.35,1.8,"CompetitionTags","CompetitionId · TagId")
        entity(5.5,1.8,"TeamMemberships","TeamId · UserId · дата")
        entity(10.3,1.8,"Users","Id · профиль")
        entity(1.35,.25,"Tags","Id · название тега")
        entity(10.3,.25,"Kernels","AuthorUserId · дата · просмотры")
        link(2.4,4.35,4.05,4.35)
        link(6.89,4.35,9.04,4.35)
        link(1.35,3.8,1.35,2.4)
        link(1.35,.79,1.35,1.25)
        link(5.5,3.8,5.5,2.4)
        link(9.49,1.8,6.7,1.8)
        link(10.3,1.25,10.3,.8)
        note(f,"Таблицы связей: CompetitionTags — соревнования и теги, TeamMemberships — команды и участники.",.10)
        save(pdf,f)

        f=slide("Три выборки отвечают на разные вопросы","Охват данных",
                "Один снимок Meta Kaggle от 6 ноября 2026 года. Единица анализа зависит от задачи.")
        rows(f,[("Динамика и темы · соревнование",
                 "12 794 записи семи типов → 706 соревнований типов Featured, Research, Playground и Getting Started."),
                ("Связь состава команды с местом · команда",
                 "458 878 строк команд Featured с итоговым местом в отдельной таблице признаков."),
                ("Прогноз · команда с ранней посылкой",
                 "Обучение: 47 118 команд из 195 соревнований. Проверка: 11 642 команды из 34 более поздних соревнований.")],gap=.17)
        note(f,"Для прогноза учитываем команды с итоговым местом и посылкой за первую неделю. Обучающие соревнования завершились до 01.01.2024, проверочные стартовали с этой даты.",.15)
        save(pdf,f)

        f=slide("Как Python превращает CSV в результаты","Программная реализация",
                "Python: pandas для CSV и группировок, PyArrow для Parquet, scikit-learn и LightGBM для моделей.")
        stages=[
            ("Чтение","CSV → таблицы\nПосылки — порциями"),
            ("Проверки","Ключи, даты,\nдопустимые строки"),
            ("Признаки","Команды → Parquet\nСчётчики первой недели"),
            ("Анализ","Доли и медианы\nМетрики модели"),
            ("Выгрузка","Сводки CSV,\nграфики PNG, PDF"),
        ]
        for i,(label,body) in enumerate(stages):
            x=.08+i*.18
            f.text(x,.59,label,fontsize=15,weight="bold",color=TEAL)
            f.text(x,.53,body,fontsize=12,va="top",linespacing=1.5)
            if i<4:
                f.text(x+.137,.588,"→",fontsize=17,color=TEAL)
        f.text(.08,.38,"Отдельный путь для тем и сообщества",fontsize=16,weight="bold")
        f.text(.08,.325,"Сводки тем и сообщества строятся напрямую из CSV. Matplotlib сохраняет графики PNG и слайды PDF.",fontsize=14)
        f.text(.08,.24,"Демо из установленного пакета",fontsize=16,weight="bold")
        f.text(.08,.18,"meta-kaggle-competitions --data demo-data --out demo-output --snapshot demo",
               fontsize=11,family="monospace",color=TEAL)
        note(f,"Результат запуска — на слайде 14. Модули, тесты и выбор методов — на слайдах 18–19.",.10)
        save(pdf,f)

        f=slide("Чаще распознаются таблицы и изображения","Темы соревнований","Тему удалось определить для 413 из 706 соревнований выбранных типов.")
        d=pd.read_csv(DATA/"themes.csv")["count"]
        bars(f,["Компьютерное зрение","Обработка языка","Табличные данные","Временные ряды","Теги не совпали","Нет записей о тегах"],d.tolist(),[.29,.22,.59,.47],"Соревнования")
        note(f,"Тему определяем по словам в тегах. При нескольких совпадениях действует заданный порядок приоритета.")
        save(pdf,f)

        f=slide("Возврат и просмотры зависят от окна","Сообщество")
        d=pd.read_csv(DATA/"retention.csv").set_index("cohort")
        k=pd.read_csv(DATA/"notebook_popularity.csv")
        f.text(.09,.70,"Вступили в другую команду за 180 дней",fontsize=16,weight="bold")
        f.text(.56,.70,"Просмотры публичных ноутбуков",fontsize=16,weight="bold")
        bars(f,["2024","2025"],(100*d.loc[[2024,2025],"rate"]).tolist(),[.12,.31,.32,.31],"Доля когорты, %",1,35)
        bars(f,k["age"].tolist(),k["median_views"].tolist(),[.60,.31,.31,.31],"Медиана просмотров",0,200)
        note(f,"Слева: год первого вступления; знаменатель — участники с полными 180 днями наблюдения. Справа: возраст публикации в днях; старые ноутбуки дольше накапливали просмотры.",.15)
        save(pdf,f)

        f=slide("Крупные команды чаще входят в топ‑10%","Итоги команд","Доля команд в верхних 10% приватного рейтинга.")
        t=pd.read_csv(DATA/"team_success_by_band.csv").query("feature == 'team_size'")
        labels=[str(a)+" чел.  (n = "+f"{b:,}".replace(","," ")+")" for a,b in zip(t.band,t.teams)]
        bars(f,labels,(100*t.top10_rate).tolist(),[.28,.24,.63,.45],"Доля команд, %",1,50)
        note(f,"Это наблюдаемая связь. Опыт участников и состав соревнований могут влиять на разницу между группами.")
        save(pdf,f)

        f=slide("Простое правило выдержало сравнение","Временная проверка прогноза","Проверка — 34 более поздних соревнования Featured, 11 642 команды.")
        f.text(.07,.66,"Обучение: дедлайн до 01.01.2024     →     Проверка: старт с 01.01.2024",fontsize=17,weight="bold")
        ax=f.add_axes([.07,.27,.85,.30]);ax.axis("off")
        s=pd.read_csv(DATA/"temporal_scores.csv").set_index("model")
        names={"submission_count":"Число посылок","lightgbm":"LightGBM","constant":"Константа"}
        arr=[[v,*[f"{s.loc[k,m]:.3f}".replace(".",",") for m in ["roc_auc","pr_auc"]]] for k,v in names.items()]
        tb=ax.table(cellText=arr,colLabels=["Ранжирование","ROC-AUC","AP"],bbox=[0,0,1,1],cellLoc="left",colWidths=[.50,.25,.25])
        tb.auto_set_font_size(False);tb.set_fontsize(17)
        for (row,_),c in tb.get_celld().items():
            c.set_edgecolor("#fafcfb");c.set_facecolor(LIGHT if row in (0,1) else "white")
        note(f,"Правило сортирует по числу посылок за 7 дней; LightGBM — по оценке попадания в топ‑10% на том же признаке. ROC-AUC оценивает порядок пар, AP учитывает точность при разных уровнях полноты.",.19)
        save(pdf,f)

        f=slide("Где заканчивается надёжный вывод","Качество данных")
        rows(f,[("Полнота","Тему распознали у 413 из 706 соревнований. Пропущенные и нераспознанные теги считаются раздельно."),
                ("Однородность","Доля топ-10% среди отобранных команд — 12,0% в обучении и 7,6% в проверке. Состав выборок различается."),
                ("Неопределённость","Для оценки разброса метрик нужно пересэмплировать соревнования целиком. Интервалы пока не рассчитаны.")],gap=.18)
        save(pdf,f)

        import json
        timed = pd.read_csv(BENCHMARK / "benchmark_summary.csv").set_index("stage")
        env = json.loads((BENCHMARK / "benchmark_environment.json").read_text(encoding="utf-8"))
        fmt = lambda value: f"{value:.2f}".replace(".", ",")
        total = timed.loc["complete"]
        f=slide("Время и память аналитического маршрута","Производительность",
                f"Цель замера — найти узкое место · {sum(env['input_bytes'].values())/1e9:.2f} ГБ исходных CSV · 5 повторов".replace(".", ","))
        ax=f.add_axes([.055,.23,.47,.47]); ax.axis("off")
        names=["Чтение CSV","Сборка признаков","Обучение + оценка","Анализ и графики","Экспорт","Весь маршрут"]
        data=[[name,fmt(row.median_s),f"{row.peak_rss_mb:.0f}"] for name,row in zip(names,timed.itertuples())]
        tab=ax.table(cellText=data,colLabels=["Этап","Медиана, с","Пик, МБ"],bbox=[0,0,1,1],
                     cellLoc="left",colWidths=[.49,.27,.24])
        tab.auto_set_font_size(False); tab.set_fontsize(12)
        for (row,_),cell in tab.get_celld().items():
            cell.set_edgecolor("#fafcfb"); cell.set_facecolor(LIGHT if row in (0,6) else "white")
        ax=f.add_axes([.53,.23,.42,.49]);ax.imshow(plt.imread(BENCHMARK / "benchmark_runtime.png"));ax.axis("off")
        cpu = env["cpu"].replace(" 8-Core Processor","")
        note(f, f"{cpu}, {env['physical_cores']} ядер / {env['logical_cores']} потоков, {env['ram_bytes']/2**30:.1f} ГиБ. "
             "Производительность: медианное время и максимум RSS, шаг 25 мс. Импорты и прогрев отдельно. В маршрут не входят когортный анализ, временная модель и PDF.",.16)
        save(pdf,f)

        import json
        scale = json.loads((BENCHMARK / "scale_result.json").read_text(encoding="utf-8"))
        dec = lambda value: f"{value:.2f}".replace(".", ",")
        one, two = scale["median"]["1"], scale["median"]["2"]
        outcome = (f"Два процесса: ускорение в {dec(one/two)} раза." if two < one else
                   "Два процесса на этом входе ускорения не дали.")
        f=slide("Как масштабируется подсчёт посылок","Проверенный эксперимент",
                f"{scale['rows']:_} реальных строк, {scale['partitions']} файлов Parquet. Два процесса на одном ПК.".replace("_", " "))
        f.text(.075,.66,"Порции → независимые счётчики → сумма по TeamId",fontsize=18,weight="bold",color=TEAL)
        bars(f,["1 процесс","2 процесса"],[one,two],[.25,.27,.58,.28],"Медиана трёх запусков, с",2)
        f.text(.075,.18,outcome+" Счётчики совпали для всех найденных команд.",fontsize=15,weight="bold")
        note(f,"Каждый процесс читает свой набор файлов и считает посылки первых 7 дней; суммируем по TeamId. Замер включает чтение, запуск процессов и объединение. Подготовка файлов и сеть вне замера.",.115)
        save(pdf,f)

        f=slide("Из трёх CSV в таблицу и график","Рабочее демо из wheel")
        f.text(.07,.72,"Вход: Competitions.csv, CompetitionTags.csv и Tags.csv",fontsize=16)
        f.text(.07,.65,"meta-kaggle-competitions --data demo-data --out demo-output --snapshot demo",
               fontsize=11, family="monospace", color=TEAL)
        f.text(.07,.57,"themes.csv · сводка",fontsize=18,weight="bold")
        preview=pd.read_csv(ROOT/"distribution/expected/themes.csv")
        keys={"nlp":"Обработка языка","no_match":"Теги не совпали","no_tags":"Нет записей о тегах"}
        for i,row in enumerate(preview.loc[preview["count"]>0].itertuples(index=False)):
            f.text(.07,.50-i*.06,f"{keys.get(row.theme,row.theme)}: {row.count}",fontsize=15)
        ax=f.add_axes([.43,.22,.52,.36])
        ax.imshow(plt.imread(ROOT/"distribution/expected/themes.png"))
        ax.axis("off")
        note(f,"Проверено в чистом окружении. Пример искусственный. Для чисел доклада нужен исходный снимок Meta Kaggle.",.14)
        save(pdf,f)

        f=slide("Что мы узнали о Kaggle","Выводы")
        rows(f,[("Соревнования","Границы выборки и качество тегов определяют, какие выводы можно сделать о темах."),
                ("Сообщество","Возврат участников и просмотры стоит сравнивать с явным окном наблюдения."),
                ("Прогноз","На проверенных поздних соревнованиях LightGBM не дал выигрыша перед числом посылок первой недели.")],gap=.18)
        source(f,.14,"Код, отчёт и результаты проекта","https://github.com/Tihon99/bd-2026")
        save(pdf,f)

        f=slide("Словарь ключевых полей","Приложение · структура данных")
        rows(f,[("Competitions и Teams","HostSegmentTitle — тип, EnabledDate и DeadlineDate — даты, TotalTeams — знаменатель. PrivateLeaderboardRank — итоговое место команды."),
                ("Submissions и TeamMemberships","SubmissionDate — момент отправки, IsAfterDeadline — признак посылки после дедлайна. RequestDate — дата заявки на вступление, UserId — участник."),
                ("Tags и Kernels","Tags.Name — название тега. MadePublicDate — дата публикации ноутбука, TotalViews и TotalVotes — накопленные просмотры и голоса.")],gap=.18)
        save(pdf,f)

        f=slide("Какие данные ограничивают выводы","Приложение · качество снимка")
        rows(f,[("Даты соревнований","В сводке 12 794 записей поле EnabledDate разобрано для всех строк. Две необычно ранние даты относятся к Community. 2026 год неполный."),
                ("Покрытие тегами","У 413 из 706 записей распознана тема. У 109 записи о тегах есть, но совпадений со словарём нет. У 184 записей о тегах нет."),
                ("Участники и публикации","Дата заявки приближает первое участие. Время накопления просмотров различается. Таблицы Datasets.csv в проверенном снимке нет.")],gap=.18)
        save(pdf,f)

        f=slide("Какие функции мы написали","Приложение · модули Python")
        for i,(name,body) in enumerate([
            ("data_loader · features · build_dataset",
             "load() и iter_chunks() читают CSV. submission_counts() считает посылки. assemble() объединяет сведения и признаки в таблицу команд."),
            ("competition_report · topics · community_report · team_report",
             "competition_themes() присваивает тему по тегам. retention() и popularity() строят сводки сообщества. summarize() в team_report сравнивает группы команд."),
            ("temporal_report · modeling · scripts/render_review.py",
             "competition_windows() отбирает соревнования по датам, early_activity() считает посылки. score() и evaluate() возвращают метрики. PDF собирается из сводных CSV."),
        ]):
            y=.72-i*.19
            f.text(.075,y,name,va="top",fontsize=17,weight="bold",color=TEAL)
            f.text(.075,y-.055,fill(body,100),va="top",fontsize=14,linespacing=1.35)
        note(f,"Код анализа организован в функции. Готовые классы моделей и инструментов берём из scikit-learn и LightGBM.",.13)
        save(pdf,f)

        f=slide("Почему выбрали эти методы","Приложение · решения и проверки")
        rows(f,[("Чтение порциями и Parquet",
                 "Посылки агрегируем по порциям, чтобы ограничить объём данных в памяти. Сохранённые признаки можно использовать при повторных расчётах."),
                ("Интерпретируемые результаты и проверка по времени",
                 "Словарь тегов делает правило темы прозрачным. Медиана меньше зависит от очень больших просмотров. Разбиение по датам отделяет более поздние старты."),
                ("Проверки на искусственных CSV",
                 "11 локальных тестов: повторяющиеся ключи, даты, темы, неполное окно возврата, граница первой недели, пересечение периодов и запуск CLI.")],gap=.17)
        save(pdf,f)

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Собрать PDF презентации из результатов проекта")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists():
        parser.error("Выберите новый выходной файл")
    main(args.out)
