#!/usr/bin/env python3
"""Generate clean printable PDF templates from photographed documents (printed text only)."""

from __future__ import annotations

from pathlib import Path

from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Flowable,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ROOT = Path(__file__).resolve().parent
ARTIFACTS = Path("/opt/cursor/artifacts/documents")

SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SERIF_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"

pdfmetrics.registerFont(TTFont("Serif", SERIF))
pdfmetrics.registerFont(TTFont("SerifBold", SERIF_BOLD))
pdfmetrics.registerFont(TTFont("Sans", SANS))
pdfmetrics.registerFont(TTFont("SansBold", SANS_BOLD))

PAGE_W, PAGE_H = A4


class FillLine(Flowable):
    """Label + solid underline stretching to the right margin."""

    def __init__(
        self,
        label: str = "",
        font: str = "Serif",
        size: float = 8.5,
        height: float = 11,
        gap: float = 3,
    ) -> None:
        super().__init__()
        self.label = label
        self.font = font
        self.size = size
        self._height = height
        self.gap = gap
        self.width = 0

    def wrap(self, availWidth: float, availHeight: float) -> tuple[float, float]:
        self.width = availWidth
        return availWidth, self._height

    def draw(self) -> None:
        self.canv.setFont(self.font, self.size)
        y = 2
        if self.label:
            self.canv.drawString(0, y, self.label)
            text_w = self.canv.stringWidth(self.label, self.font, self.size)
            x0 = text_w + self.gap
        else:
            x0 = 0
        self.canv.setStrokeColorRGB(0, 0, 0)
        self.canv.setLineWidth(0.6)
        self.canv.line(x0, y - 1, self.width, y - 1)


class DotLine(Flowable):
    def __init__(self, height: float = 12) -> None:
        super().__init__()
        self._height = height
        self.width = 0

    def wrap(self, availWidth: float, availHeight: float) -> tuple[float, float]:
        self.width = availWidth
        return availWidth, self._height

    def draw(self) -> None:
        self.canv.setStrokeColorRGB(0, 0, 0)
        self.canv.setDash(1, 2)
        self.canv.setLineWidth(0.6)
        self.canv.line(0, 3, self.width, 3)
        self.canv.setDash()


class MultiFill(Flowable):
    """Several labels on one row with fill lines between them."""

    def __init__(
        self,
        parts: list[tuple[str, float | None]],
        font: str = "Serif",
        size: float = 8.5,
        height: float = 11,
    ) -> None:
        """parts: list of (label, fixed_line_width or None for flexible)."""
        super().__init__()
        self.parts = parts
        self.font = font
        self.size = size
        self._height = height
        self.width = 0

    def wrap(self, availWidth: float, availHeight: float) -> tuple[float, float]:
        self.width = availWidth
        return availWidth, self._height

    def draw(self) -> None:
        self.canv.setFont(self.font, self.size)
        self.canv.setStrokeColorRGB(0, 0, 0)
        self.canv.setLineWidth(0.6)
        y = 2
        flex_count = sum(1 for _, w in self.parts if w is None)
        fixed = 0.0
        for label, w in self.parts:
            fixed += self.canv.stringWidth(label, self.font, self.size) + 2
            if w is not None:
                fixed += w
        flex = max(10.0, (self.width - fixed) / max(flex_count, 1)) if flex_count else 0.0
        x = 0.0
        for label, w in self.parts:
            if label:
                self.canv.drawString(x, y, label)
                x += self.canv.stringWidth(label, self.font, self.size) + 2
            if w == 0:
                continue
            line_w = flex if w is None else w
            self.canv.line(x, y - 1, x + line_w, y - 1)
            x += line_w + 4


def make_styles(
    serif: bool = True,
    body_size: float = 8.5,
    body_leading: float = 10.5,
) -> dict[str, ParagraphStyle]:
    base = "Serif" if serif else "Sans"
    bold = "SerifBold" if serif else "SansBold"
    styles = getSampleStyleSheet()
    return {
        "title": ParagraphStyle(
            "title",
            parent=styles["Normal"],
            fontName=bold,
            fontSize=13,
            leading=15,
            alignment=TA_CENTER,
            spaceAfter=4,
        ),
        "h2": ParagraphStyle(
            "h2",
            parent=styles["Normal"],
            fontName=bold,
            fontSize=9.5,
            leading=11,
            alignment=TA_CENTER,
            spaceBefore=4,
            spaceAfter=3,
        ),
        "h3": ParagraphStyle(
            "h3",
            parent=styles["Normal"],
            fontName=bold,
            fontSize=9,
            leading=11,
            alignment=TA_LEFT,
            spaceBefore=3,
            spaceAfter=2,
        ),
        "body": ParagraphStyle(
            "body",
            parent=styles["Normal"],
            fontName=base,
            fontSize=body_size,
            leading=body_leading,
            alignment=TA_JUSTIFY,
            spaceAfter=1.5,
            firstLineIndent=0,
        ),
        "left": ParagraphStyle(
            "left",
            parent=styles["Normal"],
            fontName=base,
            fontSize=body_size,
            leading=body_leading,
            alignment=TA_LEFT,
            spaceAfter=1,
        ),
        "small": ParagraphStyle(
            "small",
            parent=styles["Normal"],
            fontName=base,
            fontSize=7.5,
            leading=9,
            alignment=TA_LEFT,
            spaceAfter=1,
        ),
        "note": ParagraphStyle(
            "note",
            parent=styles["Normal"],
            fontName=base,
            fontSize=7,
            leading=8.5,
            alignment=TA_LEFT,
            spaceAfter=1,
            spaceBefore=1,
        ),
    }


def build_protocol(path: Path) -> None:
    styles = make_styles(serif=True, body_size=8.2, body_leading=10)
    font = "Serif"
    size = 8.2
    h = 10.2
    doc = SimpleDocTemplate(
        str(path),
        pagesize=A4,
        leftMargin=15 * mm,
        rightMargin=15 * mm,
        topMargin=10 * mm,
        bottomMargin=10 * mm,
        title="Протокол опроса",
    )
    s: list = []
    fl = lambda label="": FillLine(label, font, size, h)  # noqa: E731
    mf = lambda parts: MultiFill(parts, font, size, h)  # noqa: E731

    s.append(fl("Номер"))
    s.append(Spacer(1, 2 * mm))
    s.append(Paragraph("ПРОТОКОЛ ОПРОСА", styles["title"]))
    s.append(Spacer(1, 1.5 * mm))

    s.append(Paragraph("1. Личность", styles["h3"]))
    s.append(fl("Ф.И.О."))
    s.append(fl("место жительства, адрес"))
    s.append(mf([("контактный тел.", None), ("д.р.", 55), ("р.", None)]))
    s.append(mf([("паспорт серия", 55), ("номер", None)]))
    s.append(fl("документ, удостоверяющий личность"))
    s.append(fl("место работы"))
    s.append(fl("кем работает"))
    s.append(fl("образование"))
    s.append(fl("отношение к воинской обязанности"))
    s.append(fl("наличие судимости"))
    s.append(fl("дополнительные сведения"))

    s.append(Paragraph("2. СВЕДЕНИЯ ОБ ОРУЖИИ И ПРАВИЛАХ ЭКСПЛУАТАЦИИ", styles["h2"]))
    s.append(
        fl(
            "2.1. цель владения оружием (самооборона и охрана, охота, "
            "коллекционирование, спорт, образовательная)"
        )
    )
    s.append(fl("дата приобретения оружия (указать дату из разрешения)"))
    s.append(fl("вид оружия и модель"))
    s.append(
        fl(
            "(номер разрешения (серия, номер, кем выдан, дата выдачи, "
            "срок действия до))"
        )
    )
    s.append(fl())
    s.append(fl("калибр и заводской номер"))
    s.append(fl("2.2. Правила хранения оружия соблюдаются (да / нет)"))
    s.append(fl("место хранения оружия (общий адрес кв. №)"))
    s.append(fl())
    s.append(fl("Наличие сейфа:"))
    s.append(fl("1. размер металлического шкафа (сейфа)"))
    s.append(fl("2. наличие запорных устройств (металлические ящики, коробки и т.д.)"))
    s.append(fl("где хранятся ключи от сейфа"))
    s.append(fl())
    s.append(
        fl("(использование сейфа не по назначению, наличие в нем других предметов)")
    )
    s.append(fl())
    s.append(
        Paragraph(
            "(Примечание: подпись, ф.и.о. опрашиваемого, дата заполнения "
            "указывается в конце каждой страницы документа)",
            styles["note"],
        )
    )

    s.append(Paragraph("3. ПОКАЗАНИЯ ПО ФАКТУ УТРАТЫ (ХИЩЕНИЯ) ОРУЖИЯ", styles["h2"]))
    s.append(fl("3.1. Где находилось оружие на момент хищения"))
    s.append(fl())
    s.append(
        Paragraph(
            "(в сейфе, при себе, в багажнике авто и т.д. с описанием места хранения)",
            styles["note"],
        )
    )
    s.append(fl("3.2. В какое время и при каких обстоятельствах произошло хищение"))
    s.append(fl())

    s.append(Paragraph("4. СВЕДЕНИЯ ОБ ОПРОСЕ", styles["h2"]))
    s.append(fl("1. Данный документ оформлен (со слов, собственноручно)"))
    s.append(fl("2. С моих слов записано верно и мною прочитано"))
    s.append(mf([("", 220), ("(подпись опрашиваемого)", 0)]))
    s.append(
        Paragraph(
            '3. Опрос начат в "____" ____________ 20___г. в ____ час. ____ мин.',
            styles["left"],
        )
    )
    s.append(
        Paragraph(
            'окончен в "____" ____________ 20___г. в ____ час. ____ мин.',
            styles["left"],
        )
    )
    s.append(
        fl(
            "4. Протокол составлен в ПРИСУТСТВИИ "
            "(в скобках - участники, понятые, свидетели)"
        )
    )
    s.append(fl())
    s.append(fl("4.1. Присутствовали:"))
    s.append(fl("4.2. Место жительства (присутствующих лиц):"))
    s.append(
        mf(
            [
                ("4.3. Подписи участвующих лиц: 1.", 70),
                ("2.", 70),
            ]
        )
    )
    s.append(fl("4.4. Заявления от участников (замечания, дополнения)"))
    s.append(fl())
    s.append(fl("4.5. Поступили / Не поступили (подчеркнуть)"))
    s.append(fl("4.6. Жалобы и заявления"))
    s.append(fl())
    s.append(fl("4.7. Замечания к протоколу"))
    s.append(fl())
    s.append(fl("4.8. Подпись опрашиваемого лица"))
    s.append(fl("4.9. Подпись сотрудника проводившего опрос"))
    s.append(fl("Должность:"))
    s.append(fl("Ф.И.О."))
    s.append(fl("Копию протокола получил:"))
    s.append(fl("(подпись, Ф.И.О., дата)"))

    doc.build(s)


def build_rosbank(path: Path) -> None:
    styles = make_styles(serif=True, body_size=7.6, body_leading=9.2)
    doc = SimpleDocTemplate(
        str(path),
        pagesize=A4,
        leftMargin=16 * mm,
        rightMargin=16 * mm,
        topMargin=12 * mm,
        bottomMargin=14 * mm,
        title="Договор ДБО",
    )
    s: list = []
    fl = lambda label="": FillLine(label, "Serif", 7.6, 9.5)  # noqa: E731

    s.append(
        Paragraph(
            "…и КЛИЕНТОМ (как далее определено), действующими совместно как "
            "«СТОРОНЫ», а по отдельности — как «СТОРОНА».",
            styles["body"],
        )
    )
    s.append(Paragraph("1.1. ПРЕДМЕТ ДОГОВОРА", styles["h3"]))
    s.append(
        Paragraph(
            "1.1.1. В соответствии с условиями настоящего ДОГОВОРА, БАНК "
            "обязуется предоставлять КЛИЕНТУ услуги, входящие в состав Системы "
            "Дистанционного Банковского Обслуживания (как далее определено).",
            styles["body"],
        )
    )
    s.append(
        Paragraph(
            "1.1.2. Состав банковских услуг, условия и порядок их предоставления, "
            "а также особенности применения отдельных видов ПОДПИСИ (как далее "
            "определено), используемых при предоставлении услуг в рамках "
            "СИСТЕМЫ, определяются в настоящем ДОГОВОРЕ и приложениях к нему, "
            "являющихся его неотъемлемой частью.",
            styles["body"],
        )
    )
    s.append(Paragraph("2. ПОНЯТИЯ И ТЕРМИНЫ, ИСПОЛЬЗУЕМЫЕ В ДОГОВОРЕ", styles["h2"]))
    s.append(fl("3.1. МОБИЛЬНЫЙ БАНК (как далее определено) —"))

    blocks = [
        (
            "3.1.1. Регистрация Личного кабинета КЛИЕНТА в Мобильном банке "
            "осуществляется КЛИЕНТОМ самостоятельно с использованием своего "
            "логина и пароля, полученных от БАНКА в порядке, предусмотренном "
            "настоящим ДОГОВОРОМ, после установки соответствующего программного "
            "обеспечения на УСТРОЙСТВО КЛИЕНТА (как далее определено)."
        ),
        (
            "3.1.2. Приложение «РОСБАНК» устанавливается на соответствующее "
            "УСТРОЙСТВО КЛИЕНТА, обеспечивающее техническую возможность "
            "использования данного приложения, и поддерживающее функции, "
            "указанные в ПРАВИЛАХ (как далее определено)."
        ),
        (
            "3.1.3. При смене номера мобильного телефона КЛИЕНТУ необходимо "
            "произвести замену номера в СИСТЕМЕ в соответствии с порядком, "
            "установленным в СООТВЕТСТВУЮЩЕМ РАЗДЕЛЕ, _______________________________."
        ),
        (
            "3.1.4. Использование СИСТЕМЫ в целях получения банковских услуг "
            "осуществляется КЛИЕНТОМ после ознакомления и присоединения КЛИЕНТА "
            "в целом к условиям настоящего ДОГОВОРА, являющегося Договором "
            "присоединения в смысле статьи 428 ГК РФ."
        ),
        (
            "3.1.5. СООТВЕТСТВУЮЩИЙ РАЗДЕЛ представляет собой определенную "
            "совокупность информации и/или условий, которые БАНК доводит до "
            "КЛИЕНТА путем их размещения в СИСТЕМЕ (или в определенном ее "
            "подразделе), ________________________ или иным доступным КЛИЕНТУ "
            "способом. Данное действие БАНКА признается надлежащим уведомлением "
            "КЛИЕНТА об изменениях условий оказания Услуг в рамках СИСТЕМЫ."
        ),
        (
            "3.1.6. БАНК предоставляет КЛИЕНТУ право использования СИСТЕМЫ и "
            "определенных входящих в нее Услуг в соответствии с функциональными "
            "возможностями СИСТЕМЫ на условиях простой (неисключительной) "
            "лицензии. СИСТЕМА и входящее в нее программное обеспечение "
            "защищено законом и иными правовыми актами об авторских и смежных "
            "правах, а также о правовой охране программ для электронных "
            "вычислительных машин и баз данных. БАНК является правообладателем "
            "программного обеспечения СИСТЕМЫ либо обладает исключительным "
            "правом на использование СИСТЕМЫ и ее программного обеспечения на "
            "законных основаниях. БАНК имеет исключительное право на "
            "использование торгового наименования «Росбанк», а также логотипа "
            "БАНКА, который является товарным знаком, принадлежащим БАНКУ."
        ),
        (
            "3.1.7. КЛИЕНТ согласен с тем, что БАНК вправе изменять "
            "функциональные возможности СИСТЕМЫ и порядок доступа к ней, в т.ч. "
            "изменять интерфейс, набор функций, доступных инструментов и "
            "сервисов, предоставляемых КЛИЕНТУ в рамках СИСТЕМЫ."
        ),
        (
            "3.1.8. Порядок предоставления БАНКОМ Услуг в рамках СИСТЕМЫ, сроки "
            "их оказания и выполнения операций регулируются соответствующими "
            "разделами ПРАВИЛ."
        ),
        (
            "3.1.9. БАНК вправе блокировать или ограничивать ДОСТУП КЛИЕНТА к "
            "СИСТЕМЕ, ее отдельным функциям или сервисам в случаях, "
            "предусмотренных законом, ПРАВИЛАМИ и/или настоящим ДОГОВОРОМ, а "
            "также в случае выявления БАНКОМ фактов несанкционированного "
            "доступа к СИСТЕМЕ или подозрительных операций."
        ),
        (
            "3.1.10. БАНК имеет право в одностороннем порядке вносить изменения "
            "и дополнения в настоящий ДОГОВОР, предварительно уведомив об этом "
            "КЛИЕНТА не позднее чем за ________________________ до вступления "
            "изменений в силу путем размещения информации в СИСТЕМЕ, "
            "СООТВЕТСТВУЮЩЕМ РАЗДЕЛЕ или иным способом, указанным в настоящем "
            "ДОГОВОРЕ. В случае несогласия КЛИЕНТА с изменениями КЛИЕНТ имеет "
            "право расторгнуть ДОГОВОР в порядке, предусмотренном ДОГОВОРОМ, "
            "направив БАНКУ соответствующее уведомление ________________________. "
            "До момента расторжения ДОГОВОРА КЛИЕНТ обязан выполнять требования "
            "ДОГОВОРА с учетом внесенных в него изменений."
        ),
    ]
    for p in blocks:
        s.append(Paragraph(p, styles["body"]))

    s.append(Paragraph("4. ПРАВА И ОБЯЗАННОСТИ", styles["h2"]))
    s.append(Paragraph("4.1. КЛИЕНТ обязан:", styles["left"]))
    duties = [
        (
            "4.1.1. Обеспечивать конфиденциальность и неразглашение третьим "
            "лицам логинов, паролей, кодов подтверждения и иной информации, "
            "используемой для получения Услуг в рамках СИСТЕМЫ."
        ),
        (
            "4.1.2. Незамедлительно информировать БАНК обо всех случаях "
            "несанкционированного использования его идентификационных данных "
            "или иного доступа к СИСТЕМЕ, ставших ему известными. Информирование "
            "БАНКА осуществляется КЛИЕНТОМ ________________________ или при "
            "личном обращении в офис БАНКА."
        ),
        (
            "4.1.3. Своевременно знакомиться с информацией об изменениях условий "
            "настоящего ДОГОВОРА, размещаемой БАНКОМ в порядке, предусмотренном "
            "настоящим ДОГОВОРОМ."
        ),
        (
            "4.1.4. Не предпринимать действий, направленных на нарушение "
            "работоспособности СИСТЕМЫ, либо получение несанкционированного "
            "доступа к ней."
        ),
        (
            "4.1.5. Использовать СИСТЕМУ и ее функции исключительно в соответствии "
            "с их назначением, целями, определенными в ПРАВИЛАХ и настоящем "
            "ДОГОВОРЕ, а также не осуществлять действия, противоречащие "
            "применимому законодательству РФ."
        ),
        (
            "4.1.6. При изменении персональных данных, указанных КЛИЕНТОМ при "
            "заключении ДОГОВОРА, либо иных данных, необходимых для надлежащего "
            "оказания Услуг в рамках СИСТЕМЫ, КЛИЕНТ обязан своевременно "
            "информировать БАНК об указанных изменениях и предоставлять в БАНК "
            "подтверждающие документы."
        ),
        (
            "4.1.7. Соблюдать прочие требования и правила, установленные БАНКОМ "
            "и доведенные до сведения КЛИЕНТА в рамках СИСТЕМЫ."
        ),
    ]
    for p in duties:
        s.append(Paragraph(p, styles["body"]))

    def add_page_number(canvas, _doc) -> None:
        canvas.saveState()
        canvas.setFont("Serif", 10)
        canvas.drawRightString(PAGE_W - 16 * mm, 10 * mm, "1")
        canvas.restoreState()

    doc.build(s, onFirstPage=add_page_number, onLaterPages=add_page_number)


def build_inspection(path: Path) -> None:
    styles = make_styles(serif=False, body_size=8.5, body_leading=10.5)
    font = "Sans"
    doc = SimpleDocTemplate(
        str(path),
        pagesize=A4,
        leftMargin=16 * mm,
        rightMargin=16 * mm,
        topMargin=12 * mm,
        bottomMargin=14 * mm,
        title="Соглашение на проведение осмотра",
    )
    s: list = []
    fl = lambda label="": FillLine(label, font, 8.5, 11)  # noqa: E731

    for label in [
        "ОБЪЕКТ СТРАХОВАНИЯ:",
        "Номер кузова:",
        "Номер двигателя:",
        "Государственный регистрационный знак:",
        "Данные осмотра:",
    ]:
        s.append(fl(label))

    s.append(Spacer(1, 2 * mm))
    s.append(
        Paragraph(
            "Исполнитель приступает к проведению осмотра на основании полученной "
            "заявки Заказчика на выполнение работ. Исполнитель вправе знакомить "
            "с порядком и условиями проведения экспертизы. Исполнитель также "
            "оставляет за собой право вносить в Акты осмотра изменения, "
            "выявленные при осмотре.",
            styles["body"],
        )
    )
    s.append(Paragraph("2. УСЛОВИЯ ОЗНАКОМЛЕНИЯ", styles["h2"]))
    s.append(
        Paragraph(
            "2.1. Исполнитель знакомит с порядком и условиями проведения "
            "экспертизы, стоимостью услуг по проведению экспертизы и порядком "
            "оплаты за них в соответствии с тарифами Исполнителя.",
            styles["body"],
        )
    )
    s.append(Paragraph("3. СОГЛАШЕНИЕ НА ПРОВЕДЕНИЕ ОСМОТРА", styles["h2"]))
    points = [
        (
            "3.1. Информационное сообщение Заказчика является основанием для "
            "проведения работ Исполнителем в рамках заключенного Договора."
        ),
        (
            "3.2. Заказчик обеспечивает доступ Исполнителю к объекту осмотра, "
            "предоставляет условия для осмотра. Осмотр проводится при "
            "естественном или искусственном освещении, в условиях, "
            "обеспечивающих возможность проведения осмотра в соответствии с "
            "требованиями законодательства РФ."
        ),
        (
            "3.3. Заказчик обеспечивает фото- и видео-фиксацию объекта осмотра "
            "в целях обеспечения требований методических указаний и внутренних "
            "нормативных документов Исполнителя."
        ),
        "3.3.1. Фотография общего вида объекта осмотра с разных ракурсов.",
        (
            "3.3.2. Фотография узлов, агрегатов, деталей имеющих повреждения, "
            "подлежащие устранению."
        ),
        (
            "3.3.3. Фотография идентификационных номеров, маркировочных табличек "
            "и других средств идентификации объекта осмотра."
        ),
        (
            "3.3.4. Фотография спидометра (определения пробега) для транспортных "
            "средств."
        ),
        (
            "3.3.5. Фотография документов, необходимых для выполнения работ "
            "(ПТС, СТС, справки и т.д.)."
        ),
        (
            "3.3.6. Фотография объекта с места происшествия (при наличии такой "
            "возможности)."
        ),
        "Дополнительно могут быть проведены иные действия по усмотрению Исполнителя.",
        (
            "В процессе осмотра могут быть выявлены скрытые дефекты, которые "
            "могут быть обнаружены в ходе осмотра, которые фиксируются в Акте "
            "осмотра объекта осмотра. Исполнитель делает отметку в Акте осмотра "
            "о выявленных скрытых дефектах, которые могут быть признаны как "
            "скрытые повреждения."
        ),
        (
            "В случае, указанном в п. 3.3.2 Заказчик обязан быть на месте и "
            "обязан присутствовать при проведении осмотра или предоставить "
            "документ (копию), подтверждающую повреждение."
        ),
        (
            "3.4. Заказчик согласен на обработку персональных данных, "
            "предоставленных им в ходе исполнения работ, в соответствии с "
            "нормами действующего законодательства, в т.ч. в соответствии с "
            "Федеральным законом от 27.07.2006 г. №152-ФЗ «О персональных "
            "данных»."
        ),
    ]
    for p in points:
        s.append(Paragraph(p, styles["body"]))

    s.append(Paragraph("4. ОТВЕТСТВЕННОСТЬ СТОРОН", styles["h2"]))
    s.append(
        Paragraph(
            "4.1. За неисполнение или ненадлежащее выполнение своих обязательств "
            "по договору сторон или поручению одной из сторон несут "
            "ответственность в соответствии с действующим законодательством РФ.",
            styles["body"],
        )
    )

    def add_page_number(canvas, _doc) -> None:
        canvas.saveState()
        canvas.setFont("Sans", 10)
        canvas.drawRightString(PAGE_W - 16 * mm, 10 * mm, "2")
        canvas.restoreState()

    doc.build(s, onFirstPage=add_page_number, onLaterPages=add_page_number)


def build_keys(path: Path) -> None:
    styles = make_styles(serif=True, body_size=9, body_leading=12)
    doc = SimpleDocTemplate(
        str(path),
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=16 * mm,
        bottomMargin=16 * mm,
        title="Место хранения ключей",
    )
    s: list = []

    s.append(
        Paragraph(
            "3.3. В случае если в отношении ТРАНСПОРТНОГО СРЕДСТВА произошло "
            "событие, имеющее признаки страхового случая, результатом которого "
            "является его конструктивная гибель или хищение, и СОБСТВЕННИКОМ "
            "не выбрано иное, Страховщик вправе произвести выплату страхового "
            "возмещения в порядке и на условиях, предусмотренных договором "
            "страхования и правилами страхования.",
            styles["body"],
        )
    )
    s.append(Paragraph("4. МЕСТО ХРАНЕНИЯ КЛЮЧЕЙ", styles["h2"]))
    s.append(
        Paragraph(
            "4.1. В случае если в отношении ТРАНСПОРТНОГО СРЕДСТВА, "
            "оборудованного штатной противоугонной системой, а также ключами и "
            "пультами дистанционного управления, произошло событие, имеющее "
            "признаки страхового случая, СОБСТВЕННИК (водитель) обязан указать "
            "место хранения ключей и пультов, а также передать Страховщику "
            "имеющиеся комплекты ключей и пультов в порядке, предусмотренном "
            "договором страхования.",
            styles["body"],
        )
    )
    s.append(Spacer(1, 3 * mm))
    for _ in range(6):
        s.append(DotLine(14))

    s.append(Spacer(1, 10 * mm))
    s.append(Paragraph("СРЕДСТВА СВЯЗИ", styles["h2"]))
    s.append(Spacer(1, 5 * mm))

    left = (
        "владелец _______________________________<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;"
        "<font size='8'>(подпись)</font><br/><br/>"
        "тел. кв. _______________________________"
    )
    right = (
        "водитель _______________________________<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;"
        "<font size='8'>(подпись)</font><br/><br/>"
        "тел. сл. _______________________________<br/><br/>"
        "моб. тел. ______________________________"
    )
    table = Table(
        [[Paragraph(left, styles["left"]), Paragraph(right, styles["left"])]],
        colWidths=[85 * mm, 85 * mm],
    )
    table.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    s.append(table)
    doc.build(s)


def merge_pdfs(paths: list[Path], out: Path) -> None:
    from pypdf import PdfReader, PdfWriter

    writer = PdfWriter()
    for p in paths:
        reader = PdfReader(str(p))
        for page in reader.pages:
            writer.add_page(page)
    with out.open("wb") as f:
        writer.write(f)


def main() -> None:
    ROOT.mkdir(parents=True, exist_ok=True)
    ARTIFACTS.mkdir(parents=True, exist_ok=True)

    outputs = [
        (ROOT / "01-protokol-oprosa.pdf", build_protocol),
        (ROOT / "02-dogovor-dbo-rosbank.pdf", build_rosbank),
        (ROOT / "03-soglashenie-osmotr.pdf", build_inspection),
        (ROOT / "04-mesto-hraneniya-kluchey.pdf", build_keys),
    ]

    built: list[Path] = []
    for path, builder in outputs:
        builder(path)
        built.append(path)
        import pymupdf

        n = pymupdf.open(str(path)).page_count
        print(f"Wrote {path.name} ({n} page(s))")

    combined = ROOT / "blank-templates-all.pdf"
    merge_pdfs(built, combined)
    print(f"Wrote {combined.name}")

    for src in [*built, combined]:
        dst = ARTIFACTS / src.name
        dst.write_bytes(src.read_bytes())


if __name__ == "__main__":
    main()
