from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import pandas as pd
from textwrap import fill

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "reports/final"
BENCHMARK = ROOT / "benchmarks/results"
INK, TEAL, MUTED, LIGHT = "#132739", "#006e65", "#435768", "#e7f2ef"
plt.rcParams.update({"font.family":"DejaVu Sans", "axes.spines.top":False,
                     "axes.spines.right":False, "text.color":INK})
N = 0
SHORT = False


def slide(title, section, subtitle=""):
    global N
    N += 1
    fig = plt.figure(figsize=(13.33, 7.5), facecolor="#fafcfb")
    fig.text(.065,.925,section.upper(), color=TEAL, weight="bold", fontsize=13)
    fig.text(.065,.86,title,weight="bold",fontsize=26,va="top")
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
    if SHORT and N in {8,17,20}:
        plt.close(fig)
        return
    if SHORT:
        for label in fig.texts:
            if label.get_position()==(.935,.045):
                label.set_text(f"{N-sum(i<N for i in (8,17,20)):02d}")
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



def photo(f,name,rect,crop):
    ax=f.add_axes(rect)
    x,y,r,b=crop
    ax.imshow(plt.imread(ROOT / "reports" / (name+".jpg"))[y:b,x:r])
    ax.axis("off")


def lines(f,items,top=.69):
    for i,body in enumerate(items):
        f.text(.075,top-.103*i,body,fontsize=16,va="top",linespacing=1.3)


def main(output):
    with PdfPages(output, metadata={"Title":"Соревнования и сообщество Kaggle"}) as pdf:

        def txt(y,t,size=16,x=.07,b=False):
            f.text(x,y,t,fontsize=size,va="top",linespacing=1.28,color=TEAL if b else INK,weight="bold" if b else "normal")
        f=slide("Анализ соревнований и сообщества Kaggle\nпо данным Meta Kaggle","Большие данные   /   Отчёт по курсовому проекту")
        txt(.61,"Можно ли по первой неделе предсказать попадание команды в топ-10%?",19,b=True)
        txt(.45,"Дубровин Тихон, Крехов Данил, Цибиров Михаил\nГруппа 5040102/60201",18)
        txt(.285,"Научный руководитель — Никифоров Игорь Валерьевич")
        txt(.16,"Санкт-Петербург, 2026",15,b=True)
        save(pdf,f)
        f=slide("Как устроено соревнование на Kaggle","Предметная область")
        photo(f,"kaggle",[.05,.23,.49,.5],(285,91,1250,650))
        f.text(.57,.71,"Организатор публикует данные\nи задаёт метрику качества.\n\nКоманды отправляют прогнозы.\nКаждая отправка — посылка.\n\nИтоговое место определяют\nпо скрытой части теста.\n\nУчастники также публикуют\nноутбуки с кодом и пояснениями.",va="top",fontsize=16,linespacing=1.28)
        source(f,.095,"Kaggle · каталог соревнований","https://www.kaggle.com/competitions")

        txt(.215,"Источник — публичные таблицы Meta Kaggle. Для прогноза одна строка соответствует\nодной команде в соревновании. Признак — число её посылок за семь дней от старта.",14)
        save(pdf,f)
        f=slide("Задачи анализа данных Kaggle","Исходный план","Цель — описать активность сообщества и выяснить, когда можно распознать будущих лидеров.")
        for i,(k,v) in enumerate([
          ("Соревнования","Сравнить старты по годам, типам и темам, призовые фонды,\nчисло участников и команд."),
          ("Профили","Изучить уровни от Novice до Grandmaster, переходы между ними,\nвозврат после первого участия и длительность активности."),
          ("Команды","Сопоставить место с опытом, составом и посылками. Изучить,\nкогда победители объединяются и сколько работают над задачей."),
          ("Публикации","Связать просмотры и голоса с автором, возрастом, описанием и\nтегами ноутбуков и датасетов. Выделить группы тем по тегам."),
          ("Прогноз","Сравнить бустинг и простое правило для топ-10% по ранним\nпосылкам, опыту и размеру команды.")]):
            txt(.65-i*.111,k,15,.07,True);txt(.65-i*.111,v,14,.30)
        note(f,"В выводах указано, какие вопросы остались открытыми.",.103)
        save(pdf,f)
        f=slide("Что изучали другие авторы","Обзор исследований")
        items = [
            ("Kaggle Chronicles · препринт, 2025",
             "Темы обсуждений: BERTopic на форумах 418 призовых соревнований. У нас объект другой: темы самих задач по тегам 706 соревнований.",
             "https://arxiv.org/abs/2511.06304v2"),
            ("An Exploratory Study · IEEE Big Data 2025",
             "Динамика тем, посылки и показатели команд за 2010–2024 годы. Мы отдельно проверяем ранжирование по посылкам первой недели на более поздних стартах.",
             "https://ieeexplore.ieee.org/document/11401785"),
            ("Варламов и соавторы · учебная работа прошлых лет",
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
        f=slide("Как получили девять таблиц Meta Kaggle","Источник и ограничения")
        photo(f,"meta",[.055,.43,.48,.32],(283,72,1250,445))
        f.text(.56,.71,"Kaggle ежедневно обновляет открытые\nданные и исключает часть записей.\n\nМы запрашиваем файлы по одному.\nПри сбое можно повторить загрузку\nконкретной таблицы.",fontsize=15,va="top",linespacing=1.3)
        f.text(.075,.385,"Команда Kaggle CLI для скачивания файла через API",fontsize=15,weight="bold")
        f.text(.075,.32,"kaggle datasets download -d kaggle/meta-kaggle -f CompetitionTags.csv -p data/raw --unzip",family="monospace",fontsize=12,color=TEAL)

        txt(.265,"GET  /v1/datasets/download/kaggle/meta-kaggle/CompetitionTags.csv",15,b=True)
        txt(.208,"При повторной сверке запрос с datasetVersionNumber=2392 вернул HTTP 404.\nЧерез datasets/view уточнили доступную версию 2434 и получили CSV (HTTP 200).",14)
        source(f,.103,"Источник и описание файлов   ·   kaggle.com/datasets/kaggle/meta-kaggle","https://www.kaggle.com/datasets/kaggle/meta-kaggle")
        save(pdf,f)
        f=slide("Какие файлы мы получили","Локальный снимок","Слева — содержимое каталога data/raw, справа — начало файла CompetitionTags.csv.")
        photo(f,"files",[.065,.28,.435,.39],(0,0,460,327))
        photo(f,"csv",[.52,.28,.41,.39],(0,0,435,327))
        txt(.205,"Строка 126 связывает соревнование 3486 с тегом 14102. Одному соревнованию могут\nсоответствовать несколько тегов, как у соревнования 3526.",15)
        save(pdf,f)
        f=slide("ER-диаграмма девяти таблиц","Модель данных","Логические связи. Один родитель может иметь от нуля до многих дочерних записей.")
        links=[("Competitions","Teams","CompetitionId"),("Teams","Submissions","TeamId"),
               ("Teams","TeamMemberships","TeamId"),("Users","TeamMemberships","UserId"),
               ("Users","Kernels","AuthorUserId"),("Kernels","KernelTags","KernelId"),
               ("Tags","KernelTags","TagId"),("Tags","CompetitionTags","TagId"),
               ("Competitions","CompetitionTags","CompetitionId")]
        pos={"Competitions":(0,0),"Teams":(1,0),"TeamMemberships":(2,0),
             "CompetitionTags":(0,1),"Submissions":(1,1),"Users":(2,1),
             "Tags":(0,2),"KernelTags":(1,2),"Kernels":(2,2)}
        ax=f.add_axes([.055,.16,.89,.54],xlim=(-.48,2.48),ylim=(2.42,-.42))
        ax.axis("off")
        for table,(x,y) in pos.items():
            ax.add_patch(plt.Rectangle((x-.367,y-.32),.734,.64,fc=LIGHT,ec=TEAL))
            ax.text(x,y-.15,table,fontsize=14,weight="bold",ha="center",va="center")
            fields=[k for p,c,k in links if c==table]
            ax.text(x,y+.10,"PK  Id"+("     FK  "+"\nFK  ".join(fields) if fields else ""),ha="center",va="center",fontsize=11)
        for p,c,k in links:
            x,y=pos[p]
            u,v=pos[c]
            dx,dy=u-x,v-y
            ax.plot([x+.367*dx,u-.367*dx],[y+.32*dy,v-.32*dy],color=INK,lw=1.3)
            for t,label in [(.41,"1"),(.58,"0..*")]:
                ax.text(x+t*dx+.095*abs(dy),y+t*dy-.085*abs(dx),label,ha="center",va="center",fontsize=11)
        note(f,"PK — идентификатор строки. FK — ссылка на родителя. Например, у одной команды может быть много посылок.")
        save(pdf,f)
        f=slide("Три выборки отвечают на разные вопросы","Охват данных",
                "В анализ тем не вошли Community (12 046), Analytics (25) и Recruitment (17).")
        rows(f,[("Динамика и темы · соревнование",
                 "12 794 записи семи типов → 706 соревнований типов Featured, Research, Playground и Getting Started."),
                ("Связь состава команды с местом · команда",
                 "458 878 строк команд Featured с итоговым местом в отдельной таблице признаков."),
                ("Прогноз · команда с ранней посылкой",
                 "Обучение: 47 118 команд из 195 соревнований. Проверка: 11 642 команды из 34 более поздних соревнований.")],gap=.17)
        note(f,"Для прогноза учитываем команды с итоговым местом и посылкой за первую неделю. Обучающие соревнования завершились до 01.01.2024, проверочные стартовали с этой даты.",.15)
        save(pdf,f)

        f=slide("Сверка с независимой загрузкой Kaggle","Контроль источника","По всем девяти локальным CSV проверили Id. Пропусков и повторов внутри таблиц нет.")
        txt(.655,"Три файла повторно скачали из версии 2434 от 17 декабря 2026 года.",17,b=True)
        import json
        check=json.loads((ROOT/'reports/compare17.json').read_text())
        ax=f.add_axes([.07,.375,.86,.215]);ax.axis('off')
        tab=ax.table(cellText=[[k,v["local"],v["source"],v["equal_fields"],v["source_only"]] for k,v in check.items()],colLabels=["CSV","Ноябрь","Декабрь","Совпало","Только в декабре"],colWidths=[.26,.15,.15,.19,.25],bbox=[0,0,1,1],cellLoc="center")
        tab.auto_set_font_size(False);tab.set_fontsize(14)
        for (i,j),cell in tab.get_celld().items():
            cell.set_facecolor(LIGHT if not i else 'white');cell.set_edgecolor('#bfd4cf')
        txt(.325,"По Id сравнили тип, дату и адрес соревнования (Slug), пары CompetitionId и TagId,\nа также названия тегов. Все ноябрьские записи совпали по проверенным полям.",15)
        txt(.188,"Новые строки другой версии не доказывают, что в ноябре были пропуски.",15,b=True)
        note(f,"Сверка воспроизводится скриптом scripts/compare_versions.py. Независимого архива за 6 ноября нет.",.108)
        save(pdf,f)
        f=slide("Как модули Python связаны между собой","Архитектура","Стрелки показывают передачу данных. Сводки и прогноз строятся отдельными командами.")
        ax=f.add_axes([.045,.145,.91,.53],xlim=(0,12),ylim=(0,6));ax.axis("off")
        def node(x,y,t,w=2.78):
            ax.add_patch(plt.Rectangle((x-w/2,y-.46),w,.92,facecolor=LIGHT,edgecolor=TEAL))
            ax.text(x,y,t,ha='center',va='center',fontsize=12)
        def arrow(x,y,u,v):
            ax.annotate('',xy=(u,v),xytext=(x,y),arrowprops=dict(arrowstyle='->',color=TEAL,lw=1.6))
        for x,t in zip([1.5,4.5,7.5,10.5],["Kaggle API\ndownload_data.sh","Хранилище\ndata/raw/*.csv","Проверка ключей\nvalidate_snapshot","Отчёт сверки\ncompare_versions"]):node(x,5.35,t,2.52)
        for x in [1.5,4.5]:arrow(x+1.26,5.35,x+1.74,5.35)
        ax.plot([4.5,4.5,10.5],[4.89,4.56,4.56],color=TEAL);arrow(10.5,4.56,10.5,4.9)
        ax.plot([1.5,4.5],[4.56,4.56],color=TEAL)
        for j,branch in enumerate([
          ["Теги и темы\ntopics","competition_report\nТемы и годы"],
          ["Даты заявок\nread_dates","community_report\nВозврат и просмотры"],
          ["data_loader + features\nСостав и опыт","build_dataset\n→ team_report"],
          ["temporal_report\nearly_activity","modeling.evaluate\nintervals.py"]]):
            x=1.5+j*3
            node(x,3.8,branch[0]);node(x,2.36,branch[1])
            for start,end in [(4.56,4.26),(3.34,2.82),(1.90,1.35)]:arrow(x,start,x,end)
        node(6,.89,"Сводки CSV и графики PNG     →     render_defense.py     →     презентация PDF",11.7)
        note(f,"Проверка ключей запускается отдельно. Скрипт compare_versions читает также свежие CSV из второй папки.")
        save(pdf,f)
        f=slide("Что проверяет код на Python","Реализация и тестирование","Python 3.12.10    pandas 3.1.1    NumPy 2.5.4    scikit-learn 1.9.1    LightGBM 4.7.0    Matplotlib 3.11.2")
        rows(f,[("548 строк кода в src · Radon",
                 "Средняя цикломатическая сложность 35 блоков равна 2,14. Метрика учитывает ветвления и помогает выбирать участки для тестов."),
                ("15 автотестов прошли локально",
                 "Модульные тесты проверяют границу седьмого дня и дубликаты. Интеграционные проверяют сборку признаков и создание файлов отчёта."),
                ("Сквозная проверка поставки",
                 "В чистом окружении установили wheel, запустили команду на трёх CSV, сверили таблицу с эталоном и проверили наличие графика.")],start=.655,gap=.183,width=87)
        note(f,"Повторить проверки можно командами python -m unittest discover -s tests и radon cc src -s -a.",.095)
        save(pdf,f)

        f=slide("Ruff выявил три замечания к коду","Статический анализ Python")
        photo(f,"ruff",[.055,.25,.89,.49],(0,0,1120,565))
        txt(.205,"Удалили лишний импорт и включили проверку длины списков в zip. Стоит разделить\nфункцию worker в замере производительности. Её сложность равна 15 при пороге 10.",14)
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

        f=slide("Как считаем посылки за первую неделю","Реализация на Python","В temporal_report.py передаём 19 838 654 посылки в early_activity порциями по 500 000.")
        code=(ROOT/'src/temporal_report.py').read_text(encoding='utf8')
        snippet=code[code.index('        start = chunk'):code.index('    return counts.astype')]
        import textwrap
        f.text(.07,.65,textwrap.dedent(snippet).replace('mask = elapsed','mask = (elapsed').replace(' & after_deadline',' & '+chr(10)+'        after_deadline').replace('])'+chr(10),']))'+chr(10)),family='monospace',fontsize=13,va='top',color=TEAL,linespacing=1.5)
        txt(.34,r"$x_i=\sum_{j\in S_i}\mathbf{1}\{0\leq t_j-t_0<7\,\mathrm{days}\}$",23)
        txt(.20,"Sᵢ — посылки команды с подтверждённым статусом «до срока». Время t₀ — общий старт,\ntⱼ — момент посылки. Отправка ровно через семь суток уже не учитывается.",14)
        save(pdf,f)
        f=slide("В 2024 году число стартов упало с 62 до 46","Динамика соревнований","Для динамики отобрали 706 из 12 794 стартов. Исключили Community, Analytics и Recruitment.")
        d=pd.read_csv(DATA/'years.csv').set_index('year').sum(axis=1)
        ax=f.add_axes([.095,.27,.46,.39]);ax.bar(d.index,d,color=[TEAL]*16+['#91b5ae']);ax.set_xticks([2010,2014,2018,2022,2026]);ax.set_ylabel('Стартов за год')
        txt(.655,"Медианы по 706 стартам",16,.60,True)
        txt(.58,"871 команда и 1 008 участников\nна одно соревнование.",15,.60)
        txt(.43,"30 000 долларов США",17,.60,True)
        txt(.36,"Медианный призовой фонд для\n477 задач с положительной\nсуммой в долларах.",14,.60)
        note(f,"В категории Playground стало на 14 стартов меньше (26 → 12). Данные 2026 года неполные. Две ранние даты 2000 и 2001 годов относятся к исключённой категории Community.",.16)
        save(pdf,f)
        f=slide("Среди известных тем лидируют таблицы","Темы соревнований","Для Featured, Research, Playground и Getting Started охват составил 413 / 706 = 58,5%.")
        d=pd.read_csv(DATA/"themes.csv")["count"]
        bars(f,["Компьютерное зрение","Обработка языка","Табличные данные","Временные ряды","Теги не совпали","Нет записей о тегах"],d.tolist(),[.29,.22,.59,.47],"Соревнования")
        note(f,"Тема определена по словам в тегах. Без тегов остались 184 задачи, ещё у 109 нет совпадения со словарём.")
        save(pdf,f)

        f=slide("Что известно об уровнях участников","Профили","В Users.csv у 34 631 475 аккаунтов есть один код PerformanceTier на дату выгрузки.")
        txt(.645,"Код уровня",16,.08,True);txt(.645,"Аккаунты",16,.37,True)
        for i,(k,v) in enumerate([("0   Novice","0"),("1   Contributor","34 604 887"),("2   Expert","22 408"),("3   Master","3 391"),("4   Grandmaster","691"),("5   Прочие","98")]):
            txt(.57-i*.061,k,15,.08);txt(.57-i*.061,v,15,.37)
        txt(.625,"4 082 аккаунта",22,.56,True)
        txt(.535,"имеют коды 3 или 4. В файле нет\nстрок с кодом 0. Из этого нельзя\nзаключить, что новичков нет.",15,.56)
        txt(.33,"По одному снимку нельзя определить,\nсколько времени занял переход\nна следующий уровень.",15,.56)
        source(f,.108,"Коды 0–4 по исследованию уровней Kaggle, Empirical Software Engineering. Код 5 выделен отдельно.","https://link.springer.com/article/10.1007/s10664-026-10999-w")
        save(pdf,f)
        f=slide("Возврат участников и просмотры ноутбуков","Сообщество")
        d=pd.read_csv(DATA/"retention.csv").set_index("cohort")
        k=pd.read_csv(DATA/"notebook_popularity.csv")
        f.text(.09,.70,"Второй старт за 180 дней",fontsize=16,weight="bold")
        f.text(.56,.70,"Просмотры публичных ноутбуков",fontsize=16,weight="bold")
        bars(f,["2024","2025"],(100*d.loc[[2024,2025],"rate"]).tolist(),[.12,.31,.32,.31],"Доля когорты, %",1,35)
        bars(f,k["age"].tolist(),k["median_views"].tolist(),[.60,.31,.31,.31],"Медиана просмотров",0,200)
        note(f,"В когорте 2025 года повторно участвовали 89 872 из 396 918 человек с полным окном наблюдения. У 2 007 406 публикаций сравниваем накопленные просмотры, а не темп их роста.",.15)
        save(pdf,f)
        f=slide("Крупные команды чаще входят в топ‑10%","Итоги команд","458 878 команд Featured с известным местом. В скобках указано число команд в группе.")
        t=pd.read_csv(DATA/"team_success_by_band.csv").query("feature == 'team_size'")
        labels=[str(a)+" чел.  (n = "+f"{b:,}".replace(","," ")+")" for a,b in zip(t.band,t.teams)]
        bars(f,labels,(100*t.top10_rate).tolist(),[.28,.24,.63,.45],"Доля команд, %",1,50)
        note(f,"Это наблюдаемая связь. Опыт участников и состав соревнований могут влиять на разницу между группами.")
        save(pdf,f)

        f=slide("Как опыт связан с попаданием в топ-10%","Команды","Для 456 517 команд Featured известен максимум числа прошлых соревнований среди участников.")
        bars(f,["Нет опыта","1–4 старта","5 и более"],[5.75,7.87,12.60],[.22,.39,.61,.255],"Доля лидеров внутри группы, %",2)
        txt(.285,r"$y_i=\mathbf{1}\left\{\frac{r_i}{N_c}\leq0.10\right\}$",23)
        txt(.274,"Место команды делим на число команд в соревновании.\nВ группе без опыта 4 702 лидера из 81 735 команд.",14,.33)
        note(f,"Для 2 361 команды опыт неизвестен. Пустое поле ScoreFirstSubmittedDate заменили датой заявки RequestDate для расчёта истории участия. Связь с местом не доказывает причинность.",.142)
        save(pdf,f)
        f=slide("Как измеряем качество ранжирования","Методика","Лидер — команда в топ-10% закрытого рейтинга. Более высокий балл означает более высокий прогноз.")
        txt(.646,r"$\mathrm{AUC}=P(s_+>s_-)+\frac{1}{2}P(s_+=s_-)$",24,b=True)
        txt(.503,"Сравниваем баллы случайного лидера и команды вне топ-10%.\nПравильный порядок даёт единицу, равенство — половину.",16)
        txt(.366,r"$\mathrm{AP}=\sum_k (R_k-R_{k-1})\,P_k$",24,b=True)
        txt(.223,"При снижении порога k доля найденных лидеров R растёт. Каждый прирост полноты\nумножаем на точность P — долю настоящих лидеров среди отобранных команд.",15)
        save(pdf,f)
        f=slide("Сортировка по посылкам дала ROC-AUC 0,694","Временная проверка прогноза","Проверка — 34 более поздних соревнования Featured, 11 642 команды.")
        f.text(.07,.66,"Обучение: дедлайн до 01.01.2024     →     Проверка: старт с 01.01.2024",fontsize=17,weight="bold")
        ax=f.add_axes([.07,.27,.85,.30]);ax.axis("off")
        s=pd.read_csv(DATA/"temporal_scores.csv").set_index("model")
        names={"submission_count":"Число посылок","lightgbm":"LightGBM","constant":"Константа"}
        arr=[[v,*[f"{s.loc[k,m]:.4f}".replace(".",",") for m in ["roc_auc","pr_auc"]]] for k,v in names.items()]
        tb=ax.table(cellText=arr,colLabels=["Ранжирование","ROC-AUC","AP"],bbox=[0,0,1,1],cellLoc="left",colWidths=[.50,.25,.25])
        tb.auto_set_font_size(False);tb.set_fontsize(17)
        for (row,_),c in tb.get_celld().items():
            c.set_edgecolor("#fafcfb");c.set_facecolor(LIGHT if row in (0,1) else "white")
        note(f,"Правило сортирует по числу посылок за 7 дней; LightGBM — по оценке попадания в топ‑10% на том же признаке. ROC-AUC оценивает порядок пар, AP учитывает точность при разных уровнях полноты.",.19)
        save(pdf,f)

        f=slide("Насколько устойчиво сравнение моделей","Погрешность оценки","В каждом из 1 000 повторов выбираем с возвращением 34 соревнования вместе с их командами.")
        txt(.65,r"$\Delta_b=M_b(\mathrm{LightGBM})-M_b(\mathrm{count})$",22,b=True)
        txt(.522,r"$CI_{95\%}=[Q_{0.025}(\Delta),\, Q_{0.975}(\Delta)]$",22,b=True)
        txt(.396,"M — ROC-AUC или AP на одной и той же выборке. Q — квантиль разностей.\nДля ROC-AUC разность на исходной проверке равна 0,693903 − 0,694117 ≈ −0,000214.",15)
        txt(.24,"На обучении доля лидеров была 12,0%, на проверке — 7,6%.\nИнтервалы учитывают состав проверочных соревнований при фиксированной модели.",15)
        save(pdf,f)
        f=slide("Преимущество бустинга не подтверждено","Погрешность оценки","В каждом из 1 000 повторов выбираем с возвращением 34 соревнования вместе со всеми их командами.")
        ci=pd.read_csv(ROOT/"reports/bootstrap/intervals.csv",index_col=0)
        for i,key in enumerate(["auc","ap"]):
            r=ci.loc[key+"_delta"]
            ax=f.add_axes([.22,.53-.22*i,.63,.11])
            ax.axvline(0,color=MUTED,ls="--")
            ax.plot(r.iloc[:2],[0,0],lw=4,color=TEAL)
            ax.scatter(r.estimate,0,s=80,color=INK,zorder=3)
            ax.set_yticks([])
            ax.set_xticks([r.iloc[0],0,r.iloc[1]],[f"{v:.5f}".replace(".",",") for v in [r.iloc[0],0,r.iloc[1]]],fontsize=13)
            ax.spines["left"].set_visible(False)
            f.text(.075,.57-.22*i,["Δ ROC-AUC","Δ AP"][i],fontsize=15,weight="bold")
        f.text(.075,.19,"Δ = метрика LightGBM − метрика правила. Оба 95%-х интервала включают ноль.",fontsize=16,weight="bold")
        note(f,"Точка — разность на исходной проверке. Границы — квантили 2,5% и 97,5%. Модель фиксирована, разброс при переобучении здесь не измеряли.",.13)
        save(pdf,f)
        import json
        timed = pd.read_csv(BENCHMARK / "benchmark_summary.csv").set_index("stage")
        env = json.loads((BENCHMARK / "benchmark_environment.json").read_text(encoding="utf-8"))
        fmt = lambda value: f"{value:.2f}".replace(".", ",")
        total = timed.loc["complete"]
        f=slide("Больше всего времени уходит на признаки","Производительность",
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

        f=slide("Как устроена разработка","Инфраструктура","GitHub хранит код и историю изменений. Проверки описаны в .github/workflows/tests.yml.")
        photo(f,"repo",[.055,.305,.435,.35],(30,233,910,709))
        photo(f,"history",[.51,.305,.435,.35],(35,290,1220,710))
        f.text(.065,.265,"Каталоги репозитория",fontsize=16,weight="bold")
        f.text(.525,.265,"История изменений main",fontsize=16,weight="bold")
        f.text(.065,.18,"Локально используем Windows 11 и виртуальное окружение Python. В GitHub Actions",fontsize=15)
        f.text(.065,.13,"на Ubuntu настроили установку пакета, запуск тестов и сверку результата демо.",fontsize=15)
        source(f,.082,"github.com/Tihon99/bd-2026","https://github.com/Tihon99/bd-2026")
        save(pdf,f)
        f=slide("Дистрибутив Meta Kaggle v0.1.0","Поставка и запуск")
        f.text(.07,.72,"Учебный пример из ZIP содержит Competitions.csv, CompetitionTags.csv и Tags.csv",fontsize=16)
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
        note(f,"Установка после распаковки ZIP  •  python -m pip install bd_meta_kaggle-0.1.0-py3-none-any.whl",.155)
        source(f,.068,"Скачать ZIP из каталога distribution","https://github.com/Tihon99/bd-2026/tree/main/distribution")
        save(pdf,f)

        f=slide("Что показало исследование","Выводы")
        rows(f,[("Ранние посылки помогают выявлять лидеров",
                "На 11 642 командах сортировка дала ROC-AUC 0,694 и AP 0,232. В сравнении на одном признаке преимущество LightGBM не подтвердилось."),
                ("У крупных команд выше доля лидеров",
                "Среди 458 878 команд Featured в топ-10% вошли 8,4% одиночек и 39,8% команд из пяти и более человек. Это наблюдаемая связь."),
                ("Проверки можно повторить",
                "Для трёх таблиц независимо сверили ключи и выбранные поля. На восьми миллионах посылок два процесса дали те же счётчики с ускорением в 1,20 раза.")],start=.74,gap=.20,width=88)
        note(f,"Открытые вопросы — переходы между уровнями, объединения победителей, популярность датасетов, кластеры тегов и прогноз с составом команды на седьмой день.",.113)
        save(pdf,f)

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Собрать PDF презентации из результатов проекта")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--short",action="store_true")
    args = parser.parse_args()
    SHORT=args.short
    if args.out.exists():
        parser.error("Выберите новый выходной файл")
    main(args.out)
